# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""Windows x64: walk a thread's stack from a copy of it, with the modules' unwind tables (pure Python, no Win32 call).

hang_capture_windows suspends the frozen main thread only long enough to read its registers and copy its stack, then
resumes it; the walk runs afterwards on the copy. Every read is bounds-checked (the copy is a bytes object, module data
comes through a reader that answers None outside the image), so a broken or half-changed stack ends the walk instead
of faulting the office. RtlVirtualUnwind would read the stack and the tables through raw pointers: one wrong frame
size there and the office crashes.

The tables are the PE exception directory (.pdata, RUNTIME_FUNCTION) and its UNWIND_INFO codes, documented in
"x64 exception handling" (Microsoft Learn). A frame stopped inside an epilog is unwound as if it were in the body;
only the top frame can be there, and only for a few instructions.
"""
import struct

MAX_FRAMES = 48
RSP, RBP = 4, 5
UNW_FLAG_CHAININFO = 0x4
# UWOP code -> number of 16-bit slots it uses (UWOP_ALLOC_LARGE depends on its info: handled in _slots)
_SLOTS = {0: 1, 2: 1, 3: 1, 4: 2, 5: 3, 6: 2, 7: 3, 8: 2, 9: 3, 10: 1}


def _slots(op, info):
    if op == 1:
        return 2 if info == 0 else 3
    return _SLOTS.get(op, 1)


class StackCopy:
    """The copied stack: `data` read from address `low` upwards. Reads outside it answer None."""

    def __init__(self, low, data):
        self.low, self.data = low, data

    def qword(self, address):
        offset = address - self.low
        if offset < 0 or offset + 8 > len(self.data):
            return None
        return struct.unpack_from("<Q", self.data, offset)[0]


def lookup(pdata, rva):
    """The RUNTIME_FUNCTION (begin, end, unwind rva) of the .pdata bytes that holds `rva` (binary search), else None."""
    low, high = 0, len(pdata) // 12 - 1
    while low <= high:
        middle = (low + high) // 2
        begin, end, unwind = struct.unpack_from("<III", pdata, middle * 12)
        if rva < begin:
            high = middle - 1
        elif rva >= end:
            low = middle + 1
        else:
            return begin, end, unwind
    return None


def unwind_frame(regs, stack, module, rva):
    """Unwind one frame in place. `regs` maps register number -> value (RSP=4); `module` answers
    function(rva) -> (begin, end, unwind rva) or None and read(rva, size) -> bytes or None. Returns the caller's
    return address, or None when the walk must stop."""
    function = module.function(rva)
    if function is None:  # a leaf function: nothing pushed, the return address is on top
        return _pop_return(regs, stack)
    machine_frame = False
    offset_in_function = rva - function[0]
    for _depth in range(32):  # chained infos: a bounded walk even on corrupt tables
        unwind_rva = function[2]
        if unwind_rva & 1:  # an indirect entry: points at another RUNTIME_FUNCTION
            entry = module.read(unwind_rva & ~1, 12)
            if entry is None:
                return None
            function = struct.unpack("<III", entry)
            continue
        head = module.read(unwind_rva, 4)
        if head is None:
            return None
        flags, prolog, count, frame = head[0] >> 3, head[1], head[2], head[3]
        codes = module.read(unwind_rva + 4, 2 * count)
        if codes is None:
            return None
        in_prolog = offset_in_function is not None and offset_in_function < prolog
        result = _apply_codes(regs, stack, codes, count, frame & 0x0F, (frame >> 4) * 16,
                              offset_in_function if in_prolog else None)
        if result is None:
            return None
        machine_frame = machine_frame or result == "machine"
        if not flags & UNW_FLAG_CHAININFO:
            break
        chained = module.read(unwind_rva + 4 + 2 * (count + (count & 1)), 12)
        if chained is None:
            return None
        function = struct.unpack("<III", chained)
        offset_in_function = None  # the chained parent's prolog has fully run
    if machine_frame:
        return regs.get("rip")
    return _pop_return(regs, stack)


def _pop_return(regs, stack):
    address = stack.qword(regs[RSP])
    if address is None:
        return None
    regs[RSP] += 8
    return address


def _apply_codes(regs, stack, codes, count, frame_register, frame_offset, in_prolog_at):
    """Undo the prolog's effects recorded in `codes`; "machine" for a hardware/interrupt frame; None on a bad read."""
    index = 0
    while index < count:
        code_offset, op_info = codes[2 * index], codes[2 * index + 1]
        op, info = op_info & 0x0F, op_info >> 4
        slots = _slots(op, info)
        if index + slots > count:
            return None
        skip = in_prolog_at is not None and code_offset > in_prolog_at  # this prolog step has not run yet
        if not skip:
            done = _apply(regs, stack, codes, index, op, info, frame_register, frame_offset)
            if done is None:
                return None
            if done == "machine":
                return "machine"
        index += slots
    return True


def _slot(codes, index):
    return struct.unpack_from("<H", codes, 2 * index)[0]


def _apply(regs, stack, codes, index, op, info, frame_register, frame_offset):
    if op == 0:  # UWOP_PUSH_NONVOL
        value = stack.qword(regs[RSP])
        if value is None:
            return None
        regs[info] = value
        regs[RSP] += 8
    elif op == 1:  # UWOP_ALLOC_LARGE
        size = _slot(codes, index + 1) * 8 if info == 0 else struct.unpack_from("<I", codes, 2 * index + 2)[0]
        regs[RSP] += size
    elif op == 2:  # UWOP_ALLOC_SMALL
        regs[RSP] += info * 8 + 8
    elif op == 3:  # UWOP_SET_FPREG: the frame pointer was set to RSP + offset
        regs[RSP] = regs.get(frame_register, 0) - frame_offset
    elif op in (4, 5):  # UWOP_SAVE_NONVOL(_FAR)
        offset = _slot(codes, index + 1) * 8 if op == 4 else struct.unpack_from("<I", codes, 2 * index + 2)[0]
        value = stack.qword(regs[RSP] + offset)
        if value is None:
            return None
        regs[info] = value
    elif op == 10:  # UWOP_PUSH_MACHFRAME: RIP and RSP were pushed by the processor
        base = regs[RSP] + (8 if info else 0)
        rip, rsp = stack.qword(base), stack.qword(base + 24)
        if rip is None or rsp is None:
            return None
        regs["rip"], regs[RSP] = rip, rsp
        return "machine"
    # 6 (epilog marker, version 2), 7, 8, 9 (XMM saves): no effect on the integer registers
    return True


def walk(regs, stack, module_at, max_frames=MAX_FRAMES):
    """[(module name, rva)] from the top frame down. `regs` holds "rip" and the 16 integer registers;
    `module_at(address)` answers an object with .name, .base, .function(rva), .read(rva, size), or None."""
    regs = dict(regs)
    frames = []
    rip = regs.get("rip")
    while rip and len(frames) < max_frames:
        module = module_at(rip)
        if module is None:
            frames.append(("?", rip))
            if frames[:-1]:
                break  # only the top frame may be outside every module (generated code): try it as a leaf
            rip = _pop_return(regs, stack)
            continue
        rva = rip - module.base
        frames.append((module.name, rva))
        before = regs[RSP]
        rip = unwind_frame(regs, stack, module, rva)
        if rip is None or regs[RSP] <= before:
            break  # every caller's frame lies above its callee's: no progress means a corrupt stack
    return frames


def format_frames(frames):
    """["mergedlo.dll +0x2284ecd", ...] (pure); an address outside every module has no offset to keep."""
    return ["%s +0x%x" % (name, rva) if name != "?" else "? (outside every module)" for name, rva in frames]
