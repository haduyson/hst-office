# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""Windows x64: the native stack of a thread of this process as "module +offset" lines, read from another thread.

The thread is suspended only to read its registers and copy its stack, then resumed; hang_unwind_x64 walks the copy
afterwards with the modules' unwind tables, read through bounds checks (_Image). While the thread is suspended
nothing here may wait for a lock it could hold: the calls made then do not release the interpreter lock (PyDLL;
releasing it would have to take the lock's mutex, which a suspended thread waiting for the interpreter can hold for a
moment) and allocate nothing large (the heap lock). As a last resort a timer of the system thread pool resumes the
thread after FAILSAFE_MS whatever happens to this thread. Measured on Windows 11: the thread stays suspended for
about 1 ms.
"""
import ctypes
import struct
from ctypes import wintypes as wt

from . import hang_unwind_x64 as unwind
from . import hang_wait_chain
from .hang_win32_api import (API, CONTEXT_FLAGS_AT, CONTEXT_INTEGER_CONTROL, CONTEXT_SIZE, MAX_STACK, MEM_COMMIT,
                             MEM_IMAGE, READABLE, REGISTERS_AT, RIP_AT, THREAD_GET_CONTEXT, THREAD_QUERY_INFORMATION,
                             THREAD_SUSPEND_RESUME, MBI, open_thread)

FAILSAFE_MS = 2000


def _failsafe(handle):
    """A pool timer that resumes the thread after FAILSAFE_MS whatever this thread does. ResumeThread is called as
    the timer's callback: on x64 the handle arrives as its one argument, the timer's second argument is ignored."""
    timer = wt.HANDLE()
    if API["CreateTimerQueueTimer"](ctypes.byref(timer), None, API["resume_address"], handle, FAILSAFE_MS, 0, 0x8):
        return timer
    return None


def suspend_and_copy(tid):
    """(registers, StackCopy) of thread `tid`, suspended for the copy only; (None, reason) when it cannot be read."""
    access = THREAD_SUSPEND_RESUME | THREAD_GET_CONTEXT | THREAD_QUERY_INFORMATION
    handle = open_thread(tid, access)
    if not handle:
        return None, "the thread cannot be opened"
    context = ctypes.create_string_buffer(CONTEXT_SIZE + 16)
    at = (ctypes.addressof(context) + 15) & ~15
    ctypes.c_uint32.from_address(at + CONTEXT_FLAGS_AT).value = CONTEXT_INTEGER_CONTROL
    copy = ctypes.create_string_buffer(MAX_STACK)
    copy_at, region = ctypes.addressof(copy), MBI()
    region_at, region_size = ctypes.addressof(region), ctypes.sizeof(region)
    rsp_cell = ctypes.c_uint64.from_address(at + REGISTERS_AT + 8 * unwind.RSP)
    suspend, resume, get_context = API["SuspendThread"], API["ResumeThread"], API["GetThreadContext"]
    query, move = API["VirtualQueryHeld"], API["RtlMoveMemory"]
    rsp, length, reason = 0, 0, ""
    timer = _failsafe(handle)
    try:
        if suspend(handle) == 0xFFFFFFFF:
            return None, "the thread cannot be suspended"
        try:  # nothing in here waits, releases the interpreter lock or allocates a large object
            if get_context(handle, at):
                rsp = rsp_cell.value
                if query(rsp, region_at, region_size) and region.State == MEM_COMMIT:
                    length = min((region.BaseAddress or 0) + region.RegionSize - rsp, MAX_STACK)
                    if length > 0:
                        move(copy_at, rsp, length)
            else:
                reason = "the thread's registers cannot be read"
        finally:
            resume(handle)
    finally:
        if timer:
            API["DeleteTimerQueueTimer"](None, timer, wt.HANDLE(-1))  # waits for a callback already running
        API["CloseHandle"](handle)
    if reason or length <= 0:
        return None, reason or "the stack cannot be read"
    registers = {i: ctypes.c_uint64.from_address(at + REGISTERS_AT + 8 * i).value for i in range(16)}
    registers["rip"] = ctypes.c_uint64.from_address(at + RIP_AT).value
    return registers, unwind.StackCopy(rsp, ctypes.string_at(copy_at, length))


class _Image:
    """A loaded module, read through bounds checks only: its base name, image size and exception directory."""

    def __init__(self, base, size, name, pdata_rva, pdata_count):
        self.base, self.size, self.name = base, size, name
        self.pdata_rva, self.pdata_count = pdata_rva, pdata_count

    def read(self, rva, size):
        if rva < 0 or size < 0 or rva + size > self.size:
            return None
        return ctypes.string_at(self.base + rva, size)

    def function(self, rva):
        low, high = 0, self.pdata_count - 1
        while low <= high:
            middle = (low + high) // 2
            entry = self.read(self.pdata_rva + 12 * middle, 12)
            if entry is None:
                return None
            begin, end, unwind_rva = struct.unpack("<III", entry)
            if rva < begin:
                high = middle - 1
            elif rva >= end:
                low = middle + 1
            else:
                return begin, end, unwind_rva
        return None


def _query(address):
    region = MBI()
    if not API["VirtualQuery"](address, ctypes.byref(region), ctypes.sizeof(region)):
        return None
    return region


def _image_at(address):
    region = _query(address)
    if region is None or region.Type != MEM_IMAGE or region.State != MEM_COMMIT or not region.AllocationBase:
        return None
    base = region.AllocationBase
    head = _query(base)
    if head is None or head.State != MEM_COMMIT or head.Protect & 0xFF not in READABLE or head.Protect & 0x100:
        return None
    header = ctypes.string_at(base, min(head.RegionSize, 0x1000))
    if header[:2] != b"MZ" or len(header) < 0x40:
        return None
    pe = struct.unpack_from("<I", header, 0x3C)[0]
    if pe + 24 + 144 > len(header) or header[pe:pe + 4] != b"PE\0\0":
        return None
    if struct.unpack_from("<H", header, pe + 24)[0] != 0x20B:  # PE32+ only
        return None
    optional = pe + 24
    size_of_image = struct.unpack_from("<I", header, optional + 56)[0]
    directories = struct.unpack_from("<I", header, optional + 108)[0]
    pdata_rva, pdata_size = struct.unpack_from("<II", header, optional + 112 + 24) if directories > 3 else (0, 0)
    if pdata_rva + pdata_size > size_of_image:
        pdata_rva, pdata_size = 0, 0
    name = ctypes.create_unicode_buffer(1024)
    length = API["GetMappedFileNameW"](API["GetCurrentProcess"](), base, name, 1024)
    return _Image(base, size_of_image, hang_wait_chain.safe_name(name.value[:length]) or "?", pdata_rva,
                  pdata_size // 12)


def native_stack(tid):
    """["module +0xoffset", ...] of thread `tid`, top first; or one line saying why it is not available."""
    if not API.get("x64"):
        return ["Native stack: not available on this processor"]
    if tid == API["GetCurrentThreadId"]():
        return ["Native stack: not available (the capturing thread itself)"]  # suspending it would never return
    registers, stack = suspend_and_copy(tid)
    if registers is None:
        return ["Native stack: not available (%s)" % stack]
    images = []

    def module_at(address):
        for image in images:
            if image.base <= address < image.base + image.size:
                return image
        image = _image_at(address)
        if image is not None:
            images.append(image)
        return image
    return unwind.format_frames(unwind.walk(registers, stack, module_at))


