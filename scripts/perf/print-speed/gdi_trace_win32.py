# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""Win32 debug API pieces of gdi-call-tracer.py: the kernel32 calls, the x64 thread context and a debugged process
(memory, int3 breakpoints, loaded modules, DEVMODE digests)."""
import ctypes
import ctypes.wintypes as wt
import hashlib
import os

k32 = ctypes.WinDLL("kernel32", use_last_error=True)
k32.GetProcAddress.restype = ctypes.c_void_p
k32.GetProcAddress.argtypes = [ctypes.c_void_p, ctypes.c_char_p]
k32.LoadLibraryW.restype = ctypes.c_void_p
k32.LoadLibraryW.argtypes = [ctypes.c_wchar_p]
k32.LoadLibraryExW.restype = ctypes.c_void_p
k32.LoadLibraryExW.argtypes = [ctypes.c_wchar_p, ctypes.c_void_p, wt.DWORD]
k32.ReadProcessMemory.argtypes = [wt.HANDLE, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_size_t, ctypes.c_void_p]
k32.WriteProcessMemory.argtypes = [wt.HANDLE, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_size_t, ctypes.c_void_p]
k32.FlushInstructionCache.argtypes = [wt.HANDLE, ctypes.c_void_p, ctypes.c_size_t]
k32.GetThreadContext.argtypes = [wt.HANDLE, ctypes.c_void_p]
k32.SetThreadContext.argtypes = [wt.HANDLE, ctypes.c_void_p]
k32.WaitForDebugEvent.argtypes = [ctypes.c_void_p, wt.DWORD]
k32.ContinueDebugEvent.argtypes = [wt.DWORD, wt.DWORD, wt.DWORD]
k32.GetFinalPathNameByHandleW.argtypes = [wt.HANDLE, ctypes.c_wchar_p, wt.DWORD, wt.DWORD]
k32.CloseHandle.argtypes = [wt.HANDLE]

DBG_CONTINUE, DBG_NOT_HANDLED = 0x00010002, 0x80010001
EXC_BREAKPOINT, EXC_SINGLE_STEP = 0x80000003, 0x80000004
CTX_SIZE, CTX_FLAGS_OFF, CTX_FULL = 1232, 0x30, 0x10000B
OFF = {"eflags": 0x44, "rax": 0x78, "rcx": 0x80, "rdx": 0x88, "rsp": 0x98, "r8": 0xB8, "r9": 0xC0, "rip": 0xF8}


class Context:
    """The CONTEXT of an x64 thread, 16-byte aligned; registers by name."""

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


def export_address(dll, name):
    """Address of an export in this process (system DLLs load at the same address in the debuggee)."""
    return k32.GetProcAddress(k32.LoadLibraryW(dll), name.encode())


def export_rva(path, symbol):
    """(module file name, rva) of an export of a DLL, read without running the DLL; None when absent."""
    image = k32.LoadLibraryExW(path, None, 0x1)  # DONT_RESOLVE_DLL_REFERENCES: only to read the export
    address = k32.GetProcAddress(image, symbol.encode()) if image else None
    return (os.path.basename(path), address - image) if address else None


class DebuggedProcess:
    """Memory, int3 breakpoints and modules of the process being debugged."""

    def __init__(self):
        self.proc = None
        self.modules = []           # (base, name)
        self.entries = {}           # address -> function name, not yet armed or armed
        self.armed = {}             # address -> original byte
        self.on_module = None       # called with (base, name) for every module loaded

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
        if self.on_module:
            self.on_module(base, name)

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
