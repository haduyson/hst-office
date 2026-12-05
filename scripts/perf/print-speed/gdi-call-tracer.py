# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""Times selected GDI / spooler API calls of one process with the Win32 debug API (no debugger install needed).

  python gdi_call_tracer.py --out trace.csv [--set coarse|fine|all] [--count-only NAMES] -- program.exe args...

A breakpoint sits on the entry of every traced export; at a hit the return address gets a breakpoint too, so each
call yields one CSV row: seconds since start, thread id, depth, function, duration in ms, return value, caller
(module+offset of the return address) and a short description of the arguments (DEVMODE digest for ResetDCW,
CreateDCW, CreateICW, DocumentPropertiesW). Functions named in --count-only are only counted (no return breakpoint):
their per-call cost under a debugger would dominate. Every debug event costs the traced thread some 0.1 ms, so
compare totals of a traced run with an untraced run before trusting small numbers.
"""
import argparse
import collections
import ctypes
import ctypes.wintypes as wt
import hashlib
import os
import subprocess
import sys
import time

k32 = ctypes.WinDLL("kernel32", use_last_error=True)
k32.GetProcAddress.restype = ctypes.c_void_p
k32.GetProcAddress.argtypes = [ctypes.c_void_p, ctypes.c_char_p]
k32.LoadLibraryW.restype = ctypes.c_void_p
k32.LoadLibraryW.argtypes = [ctypes.c_wchar_p]
k32.ReadProcessMemory.argtypes = [wt.HANDLE, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_size_t, ctypes.c_void_p]
k32.WriteProcessMemory.argtypes = [wt.HANDLE, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_size_t, ctypes.c_void_p]
k32.FlushInstructionCache.argtypes = [wt.HANDLE, ctypes.c_void_p, ctypes.c_size_t]
k32.GetThreadContext.argtypes = [wt.HANDLE, ctypes.c_void_p]
k32.SetThreadContext.argtypes = [wt.HANDLE, ctypes.c_void_p]
k32.WaitForDebugEvent.argtypes = [ctypes.c_void_p, wt.DWORD]
k32.ContinueDebugEvent.argtypes = [wt.DWORD, wt.DWORD, wt.DWORD]
k32.GetFinalPathNameByHandleW.argtypes = [wt.HANDLE, ctypes.c_wchar_p, wt.DWORD, wt.DWORD]
k32.CloseHandle.argtypes = [wt.HANDLE]

COARSE = {
    "gdi32.dll": ["CreateDCW", "CreateICW", "ResetDCW", "StartDocW", "StartPage", "EndPage", "EndDoc", "AbortDoc"],
    "winspool.drv": ["DocumentPropertiesW", "OpenPrinterW", "ClosePrinter", "GetPrinterW", "DeviceCapabilitiesW",
                     "EnumPrintersW", "GetDefaultPrinterW"],
}
FINE = {
    "gdi32.dll": ["ExtTextOutW", "PolyPolygon", "Polygon", "Polyline", "PolyBezier", "PolyDraw", "StretchDIBits",
                  "BitBlt", "StretchBlt", "Rectangle", "PatBlt", "CreateFontIndirectW", "GetGlyphOutlineW",
                  "ExtEscape", "Escape", "GetDeviceCaps", "SetDIBitsToDevice", "FillPath", "StrokePath",
                  "StrokeAndFillPath", "ExtSelectClipRgn", "SelectClipPath", "GetTextMetricsW",
                  "GetOutlineTextMetricsW", "GetFontData", "GetCharABCWidthsW", "GetGlyphIndicesW",
                  "ExtCreateRegion", "GdiAlphaBlend", "MaskBlt", "PlgBlt", "DeleteDC"],
}

DBG_CONTINUE, DBG_NOT_HANDLED = 0x00010002, 0x80010001
EXC_BREAKPOINT, EXC_SINGLE_STEP = 0x80000003, 0x80000004
CTX_SIZE, CTX_FLAGS_OFF, CTX_FULL = 1232, 0x30, 0x10000B
OFF = {"eflags": 0x44, "rax": 0x78, "rcx": 0x80, "rdx": 0x88, "rsp": 0x98, "r8": 0xB8, "r9": 0xC0, "rip": 0xF8}


class Context:
    def __init__(self):
        self.raw = ctypes.create_string_buffer(CTX_SIZE + 16)
        base = ctypes.addressof(self.raw)
        self.addr = (base + 15) & ~15

    def get(self, thread):
        ctypes.memset(self.addr, 0, CTX_SIZE)
        ctypes.c_uint32.from_address(self.addr + CTX_FLAGS_OFF).value = CTX_FULL
        if not k32.GetThreadContext(thread, self.addr):
            raise OSError(ctypes.get_last_error(), "GetThreadContext")

    def set(self, thread):
        if not k32.SetThreadContext(thread, self.addr):
            raise OSError(ctypes.get_last_error(), "SetThreadContext")

    def __getitem__(self, name):
        kind = ctypes.c_uint32 if name == "eflags" else ctypes.c_uint64
        return kind.from_address(self.addr + OFF[name]).value

    def __setitem__(self, name, value):
        kind = ctypes.c_uint32 if name == "eflags" else ctypes.c_uint64
        kind.from_address(self.addr + OFF[name]).value = value


class Tracer:
    def __init__(self, out, timed, counted):
        self.out = out
        self.proc = None
        self.threads = {}
        self.modules = []           # (base, name)
        self.entries = {}           # address -> function name, not yet armed or armed
        self.armed = {}             # address -> original byte
        self.ret_wait = collections.Counter()
        self.stacks = collections.defaultdict(list)
        self.stepping = {}
        self.counted = counted
        self.counts = collections.Counter()
        self.count_callers = collections.Counter()
        self.other_exceptions = collections.Counter()
        self.ctx = Context()
        self.t0 = time.perf_counter()
        self.skip = None            # (module file name, rva, calls to let through once the job has started)
        self.skip_address = None
        self.skip_seen = self.skipped = 0
        self.job_started = False
        for dll, names in timed.items():
            handle = k32.LoadLibraryW(dll)
            for name in names:
                address = k32.GetProcAddress(handle, name.encode())
                if address:
                    self.entries.setdefault(address, name)
                else:
                    print(f"no export {dll}!{name}", file=sys.stderr)

    def read(self, address, size):
        buf = ctypes.create_string_buffer(size)
        got = ctypes.c_size_t()
        if not k32.ReadProcessMemory(self.proc, address, buf, size, ctypes.byref(got)):
            return None
        return buf.raw[:got.value]

    def write(self, address, data):
        done = ctypes.c_size_t()
        ok = k32.WriteProcessMemory(self.proc, address, data, len(data), ctypes.byref(done))
        if ok:
            k32.FlushInstructionCache(self.proc, address, len(data))
        return bool(ok)

    def arm(self, address):
        if address in self.armed:
            return self.write(address, b"\xCC")
        orig = self.read(address, 1)
        if not orig or not self.write(address, b"\xCC"):
            return False
        self.armed[address] = orig
        return True

    def arm_pending(self):
        for address in self.entries:
            if address not in self.armed:
                self.arm(address)

    def module_of(self, address):
        best = None
        for base, name in self.modules:
            if base <= address and (best is None or base > best[0]):
                best = (base, name)
        return f"{best[1]}+0x{address - best[0]:x}" if best else f"0x{address:x}"

    def add_module(self, hfile, base):
        name = "?"
        if hfile:
            buf = ctypes.create_unicode_buffer(600)
            if k32.GetFinalPathNameByHandleW(hfile, buf, 600, 0):
                name = os.path.basename(buf.value)
            k32.CloseHandle(hfile)
        self.modules.append((base, name))
        if self.skip and self.skip_address is None and name.lower() == self.skip[0].lower():
            self.skip_address = base + self.skip[1]
            self.arm(self.skip_address)

    def devmode(self, pointer):
        if not pointer:
            return "dm=null"
        head = self.read(pointer, 220)
        if not head or len(head) < 100:
            return "dm=unreadable"
        size = int.from_bytes(head[68:70], "little") + int.from_bytes(head[70:72], "little")
        whole = self.read(pointer, size) or head
        short = lambda o: int.from_bytes(head[o:o + 2], "little", signed=True)  # noqa: E731
        fields = int.from_bytes(head[72:76], "little")
        return (f"dm={hashlib.md5(whole).hexdigest()[:8]}/{size}b fields=0x{fields:x} orient={short(76)} "
                f"paper={short(78)} len={short(80)} wid={short(82)} copies={short(86)} quality={short(90)} "
                f"yres={short(96)}")

    def describe(self, name, ctx):
        if name == "ResetDCW":
            return self.devmode(ctx["rdx"])
        if name in ("CreateDCW", "CreateICW"):
            return self.devmode(ctx["r9"])
        if name == "DocumentPropertiesW":
            stack = self.read(ctx["rsp"] + 0x28, 16) or b"\0" * 16
            mode = int.from_bytes(stack[8:12], "little")
            return f"fMode=0x{mode:x} in:{self.devmode(int.from_bytes(stack[0:8], 'little')) if mode & 8 else '-'}"
        if name == "GetDeviceCaps":
            return f"index={ctx['rdx'] & 0xffffffff}"
        return ""

    def on_breakpoint(self, tid, address):
        thread = self.threads[tid]
        ctx = self.ctx
        ctx.get(thread)
        now = time.perf_counter()
        name = self.entries.get(address)
        stack = self.stacks[tid]
        if name == "StartDocW":
            self.job_started = True
        if address == self.skip_address and self.job_started:
            self.skip_seen += 1
            if self.skip_seen > self.skip[2]:
                # Return true at once, as the function does when the requested paper is the paper already set.
                ret_raw = self.read(ctx["rsp"], 8)
                ctx["rax"] = 1
                ctx["rip"] = int.from_bytes(ret_raw, "little")
                ctx["rsp"] = ctx["rsp"] + 8
                ctx.set(thread)
                self.skipped += 1
                return
        if name:
            ret_raw = self.read(ctx["rsp"], 8)
            ret = int.from_bytes(ret_raw, "little") if ret_raw else 0
            if name in self.counted:
                self.counts[name] += 1
                self.count_callers[(name, self.module_of(ret).split("+")[0])] += 1
            elif ret and self.arm(ret):
                self.ret_wait[ret] += 1
                stack.append((name, now, ret, ctx["rsp"] + 8, self.describe(name, ctx)))
        elif stack and stack[-1][2] == address and ctx["rsp"] == stack[-1][3]:
            fname, start, ret, _, text = stack.pop()
            self.ret_wait[address] -= 1
            self.out.write(f"{start - self.t0:.4f},{tid},{len(stack)},{fname},{(now - start) * 1000:.2f},"
                           f"0x{ctx['rax'] & 0xffffffffffffffff:x},{self.module_of(ret)},{text}\n")
        self.write(address, self.armed[address])
        ctx["rip"] = address
        ctx["eflags"] = ctx["eflags"] | 0x100
        ctx.set(thread)
        self.stepping[tid] = address

    def on_single_step(self, tid):
        address = self.stepping.pop(tid)
        if address in self.entries or self.ret_wait[address] > 0 or address == self.skip_address:
            self.write(address, b"\xCC")

    def run(self, command, env):
        class StartupInfo(ctypes.Structure):
            _fields_ = [("cb", wt.DWORD), ("r1", wt.LPWSTR), ("desktop", wt.LPWSTR), ("title", wt.LPWSTR),
                        ("x", wt.DWORD), ("y", wt.DWORD), ("xs", wt.DWORD), ("ys", wt.DWORD), ("xc", wt.DWORD),
                        ("yc", wt.DWORD), ("fill", wt.DWORD), ("flags", wt.DWORD), ("show", wt.WORD),
                        ("r2", wt.WORD), ("r3", ctypes.c_void_p), ("i", wt.HANDLE), ("o", wt.HANDLE),
                        ("e", wt.HANDLE)]

        class ProcessInfo(ctypes.Structure):
            _fields_ = [("process", wt.HANDLE), ("thread", wt.HANDLE), ("pid", wt.DWORD), ("tid", wt.DWORD)]

        for key, value in env.items():
            os.environ[key] = value
        # The python.exe of an office exports its own bootstrap variables: another office must not inherit them.
        for key in ("URE_BOOTSTRAP", "UNO_PATH", "PYTHONHOME", "PYTHONPATH"):
            os.environ.pop(key, None)
        target = os.path.dirname(os.path.abspath(command[0])).lower()
        os.environ["PATH"] = ";".join(p for p in os.environ.get("PATH", "").split(";")
                                      if "\\program" not in p.lower() or p.lower().startswith(target))
        start, info = StartupInfo(), ProcessInfo()
        start.cb = ctypes.sizeof(start)
        line = ctypes.create_unicode_buffer(subprocess.list2cmdline(command))
        if not k32.CreateProcessW(None, line, None, None, False, 0x2, None, None, ctypes.byref(start),
                                  ctypes.byref(info)):  # DEBUG_ONLY_THIS_PROCESS
            raise OSError(ctypes.get_last_error(), "CreateProcessW")
        self.t0 = time.perf_counter()
        event = ctypes.create_string_buffer(200)
        first_break = True
        exit_code = None
        u32 = lambda o: int.from_bytes(event.raw[o:o + 4], "little")  # noqa: E731
        u64 = lambda o: int.from_bytes(event.raw[o:o + 8], "little")  # noqa: E731
        while True:
            if not k32.WaitForDebugEvent(event, 0xFFFFFFFF):
                raise OSError(ctypes.get_last_error(), "WaitForDebugEvent")
            code, pid, tid = u32(0), u32(4), u32(8)
            status = DBG_CONTINUE
            if code == 3:
                self.proc = u64(24)
                self.threads[tid] = u64(32)
                self.add_module(u64(16), u64(40))
                self.arm_pending()
            elif code == 2:
                self.threads[tid] = u64(16)
            elif code == 4:
                self.threads.pop(tid, None)
            elif code == 6:
                self.add_module(u64(16), u64(24))
                self.arm_pending()
            elif code == 5:
                exit_code = u32(16)
            elif code == 1:
                exc, address = u32(16), u64(32)
                if exc == EXC_BREAKPOINT and address in self.armed:
                    self.on_breakpoint(tid, address)
                elif exc == EXC_BREAKPOINT and first_break:
                    first_break = False
                elif exc == EXC_SINGLE_STEP and tid in self.stepping:
                    self.on_single_step(tid)
                else:
                    self.other_exceptions[f"0x{exc:x}"] += 1
                    status = DBG_NOT_HANDLED
            k32.ContinueDebugEvent(pid, tid, status)
            if code == 5:
                break
        total = time.perf_counter() - self.t0
        self.out.write(f"#total_s,{total:.3f},exit,{exit_code}\n")
        if self.skip:
            self.out.write(f"#skip,{self.skip[0]},rva=0x{self.skip[1]:x},seen_in_job={self.skip_seen},"
                           f"skipped={self.skipped}\n")
        for name, count in sorted(self.counts.items()):
            self.out.write(f"#count,{name},{count}\n")
        for (name, module), count in sorted(self.count_callers.items()):
            self.out.write(f"#count_caller,{name},{module},{count}\n")
        for exc, count in self.other_exceptions.items():
            self.out.write(f"#exception,{exc},{count}\n")
        unarmed = [n for a, n in self.entries.items() if a not in self.armed]
        if unarmed:
            self.out.write(f"#unarmed,{' '.join(unarmed)}\n")
        return exit_code


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", required=True)
    parser.add_argument("--set", default="coarse", choices=["coarse", "fine", "all"])
    parser.add_argument("--count-only", default="")
    parser.add_argument("--timed", default="", help="extra gdi32/user32 exports to time, comma separated")
    parser.add_argument("--skip-export", default="",
                        help="PATH\\module.dll!decorated_name:N  inside the print job let the first N calls of this "
                             "bool function run, then make every later call return true without running it")
    parser.add_argument("command", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    command = args.command[1:] if args.command[:1] == ["--"] else args.command
    timed = {}
    for chosen in ([COARSE] if args.set == "coarse" else [COARSE, FINE]):
        for dll, names in chosen.items():
            timed.setdefault(dll, []).extend(names)
    extra = list(filter(None, args.timed.split(",")))
    timed["gdi32.dll"] = timed.get("gdi32.dll", []) + extra
    counted = set(filter(None, args.count_only.split(",")))
    if args.set == "fine":
        counted |= set(FINE["gdi32.dll"]) - set(extra)
    with open(args.out, "w", encoding="utf-8") as out:
        out.write("t_s,tid,depth,function,ms,ret,caller,args\n")
        tracer = Tracer(out, timed, counted)
        if args.skip_export:
            target, keep = args.skip_export.rsplit(":", 1)
            path, symbol = target.split("!", 1)
            k32.LoadLibraryExW.restype = ctypes.c_void_p
            k32.LoadLibraryExW.argtypes = [ctypes.c_wchar_p, ctypes.c_void_p, wt.DWORD]
            image = k32.LoadLibraryExW(path, None, 0x1)  # DONT_RESOLVE_DLL_REFERENCES: only to read the export
            address = k32.GetProcAddress(image, symbol.encode()) if image else None
            if not address:
                raise SystemExit(f"cannot resolve {args.skip_export}")
            tracer.skip = (os.path.basename(path), address - image, int(keep))
        code = tracer.run(command, {"_NO_DEBUG_HEAP": "1"})
    print(f"exit {code}")


if __name__ == "__main__":
    main()
