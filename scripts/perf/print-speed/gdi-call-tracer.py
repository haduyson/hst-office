# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""Times selected GDI / spooler API calls of one process with the Win32 debug API (no debugger install needed).

  python gdi-call-tracer.py --out trace.csv [--set coarse|fine|all] [--count-only NAMES] -- program.exe args...

A breakpoint sits on the entry of every traced export; at a hit the return address gets a breakpoint too, so each
call yields one CSV row: seconds since start, thread id, depth, function, duration in ms, return value, caller
(module+offset of the return address) and a short description of the arguments (DEVMODE digest for ResetDCW,
CreateDCW, CreateICW, DocumentPropertiesW). Functions named in --count-only are only counted (no return breakpoint):
their per-call cost under a debugger would dominate. Every debug event costs the traced thread some 0.1 ms, so
compare totals of a traced run with an untraced run before trusting small numbers. Copy gdi_trace_win32.py and
gdi_trace_debug_loop.py next to it.
"""
import argparse
import collections
import sys
import time

import gdi_trace_debug_loop
from gdi_trace_win32 import Context, DebuggedProcess, export_address, export_rva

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


class Tracer(DebuggedProcess):
    def __init__(self, out, timed, counted):
        super().__init__()
        self.out = out
        self.threads = {}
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
        self.on_module = self.arm_skip
        for dll, names in timed.items():
            for name in names:
                address = export_address(dll, name)
                if address:
                    self.entries.setdefault(address, name)
                else:
                    print(f"no export {dll}!{name}", file=sys.stderr)

    def arm_skip(self, base, name):
        if self.skip and self.skip_address is None and name.lower() == self.skip[0].lower():
            self.skip_address = base + self.skip[1]
            self.arm(self.skip_address)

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

    def summary(self, total, exit_code):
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
            found = export_rva(*target.split("!", 1))
            if not found:
                raise SystemExit(f"cannot resolve {args.skip_export}")
            tracer.skip = (found[0], found[1], int(keep))
        total, code = gdi_trace_debug_loop.run(tracer, command, {"_NO_DEBUG_HEAP": "1"})
        tracer.summary(total, code)
    print(f"exit {code}")


if __name__ == "__main__":
    main()
