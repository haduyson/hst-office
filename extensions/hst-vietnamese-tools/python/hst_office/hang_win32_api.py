# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""Windows entry points for the hang capture (hang_capture_windows, hang_native_stack_windows), loaded once.

prepare() runs on the heartbeat thread long before any capture: at capture time nothing takes the loader lock, which
a frozen main thread may hold. The calls used while the main thread is suspended come from a PyDLL: they keep the
interpreter lock (see hang_native_stack_windows).
"""
import ctypes
import platform
from ctypes import wintypes as wt

THREAD_SUSPEND_RESUME, THREAD_GET_CONTEXT, THREAD_QUERY_INFORMATION = 0x2, 0x8, 0x40
THREAD_QUERY_LIMITED, PROCESS_QUERY_LIMITED = 0x800, 0x1000
CONTEXT_SIZE, CONTEXT_FLAGS_AT, CONTEXT_INTEGER_CONTROL = 0x4D0, 0x30, 0x100003  # CONTEXT_AMD64 | CONTROL | INTEGER
REGISTERS_AT, RIP_AT = 0x78, 0xF8  # Rax..R15 in their encoding order, then Rip
MAX_STACK = 1024 * 1024
MEM_COMMIT, MEM_IMAGE = 0x1000, 0x1000000
READABLE = (0x02, 0x04, 0x08, 0x20, 0x40, 0x80)
WCT_FLAGS = 0x7  # WCT_OUT_OF_PROC_FLAG | WCT_OUT_OF_PROC_COM_FLAG | WCT_OUT_OF_PROC_CS_FLAG
WCT_MAX_NODES = 16
API = {}


class MBI(ctypes.Structure):
    _fields_ = [("BaseAddress", ctypes.c_void_p), ("AllocationBase", ctypes.c_void_p),
                ("AllocationProtect", wt.DWORD), ("PartitionId", wt.WORD), ("RegionSize", ctypes.c_size_t),
                ("State", wt.DWORD), ("Protect", wt.DWORD), ("Type", wt.DWORD)]


class _LockObject(ctypes.Structure):
    _fields_ = [("ObjectName", ctypes.c_wchar * 128), ("Timeout", ctypes.c_longlong), ("Alertable", wt.BOOL)]


class _ThreadObject(ctypes.Structure):
    _fields_ = [("ProcessId", wt.DWORD), ("ThreadId", wt.DWORD), ("WaitTime", wt.DWORD),
                ("ContextSwitches", wt.DWORD)]


class _NodeUnion(ctypes.Union):
    _fields_ = [("LockObject", _LockObject), ("ThreadObject", _ThreadObject)]


class Node(ctypes.Structure):  # WAITCHAIN_NODE_INFO, 280 bytes
    _fields_ = [("ObjectType", ctypes.c_int), ("ObjectStatus", ctypes.c_int), ("u", _NodeUnion)]


WNDENUMPROC = ctypes.WINFUNCTYPE(wt.BOOL, wt.HWND, wt.LPARAM)


def _fn(lib, name, restype, *argtypes):
    function = getattr(lib, name)
    function.restype, function.argtypes = restype, argtypes
    return function


def prepare():
    """Load every entry point once, on the watching thread, long before a capture. False when unavailable."""
    if API:
        return True
    k32, adv, u32 = ctypes.WinDLL("kernel32"), ctypes.WinDLL("advapi32"), ctypes.WinDLL("user32")
    k32_held = ctypes.PyDLL("kernel32")  # calls that keep the interpreter lock: used while the thread is suspended
    pointer, size = ctypes.c_void_p, ctypes.c_size_t
    api = {
        "OpenThread": _fn(k32, "OpenThread", wt.HANDLE, wt.DWORD, wt.BOOL, wt.DWORD),
        "OpenProcess": _fn(k32, "OpenProcess", wt.HANDLE, wt.DWORD, wt.BOOL, wt.DWORD),
        "CloseHandle": _fn(k32, "CloseHandle", wt.BOOL, wt.HANDLE),
        "VirtualQuery": _fn(k32, "VirtualQuery", size, pointer, pointer, size),
        "GetMappedFileNameW": _fn(k32, "K32GetMappedFileNameW", wt.DWORD, wt.HANDLE, pointer, wt.LPWSTR, wt.DWORD),
        "QueryFullProcessImageNameW": _fn(k32, "QueryFullProcessImageNameW", wt.BOOL, wt.HANDLE, wt.DWORD,
                                          wt.LPWSTR, ctypes.POINTER(wt.DWORD)),
        "GetThreadTimes": _fn(k32, "GetThreadTimes", wt.BOOL, wt.HANDLE, *([ctypes.POINTER(ctypes.c_ulonglong)] * 4)),
        "CreateTimerQueueTimer": _fn(k32, "CreateTimerQueueTimer", wt.BOOL, ctypes.POINTER(wt.HANDLE), wt.HANDLE,
                                     pointer, pointer, wt.DWORD, wt.DWORD, wt.ULONG),
        "DeleteTimerQueueTimer": _fn(k32, "DeleteTimerQueueTimer", wt.BOOL, wt.HANDLE, wt.HANDLE, wt.HANDLE),
        "GetCurrentProcess": _fn(k32, "GetCurrentProcess", wt.HANDLE),
        "GetCurrentThreadId": _fn(k32, "GetCurrentThreadId", wt.DWORD),
        "SuspendThread": _fn(k32_held, "SuspendThread", wt.DWORD, wt.HANDLE),
        "ResumeThread": _fn(k32_held, "ResumeThread", wt.DWORD, wt.HANDLE),
        "GetThreadContext": _fn(k32_held, "GetThreadContext", wt.BOOL, wt.HANDLE, pointer),
        "VirtualQueryHeld": _fn(k32_held, "VirtualQuery", size, pointer, pointer, size),
        "RtlMoveMemory": _fn(k32_held, "RtlMoveMemory", None, pointer, pointer, size),
        "OpenWct": _fn(adv, "OpenThreadWaitChainSession", wt.HANDLE, wt.DWORD, pointer),
        "GetWct": _fn(adv, "GetThreadWaitChain", wt.BOOL, wt.HANDLE, size, wt.DWORD, wt.DWORD,
                      ctypes.POINTER(wt.DWORD), ctypes.POINTER(Node), ctypes.POINTER(wt.BOOL)),
        "CloseWct": _fn(adv, "CloseThreadWaitChainSession", None, wt.HANDLE),
        "EnumThreadWindows": _fn(u32, "EnumThreadWindows", wt.BOOL, wt.DWORD, WNDENUMPROC, wt.LPARAM),
        "GetClassNameW": _fn(u32, "GetClassNameW", ctypes.c_int, wt.HWND, wt.LPWSTR, ctypes.c_int),
        "IsWindowVisible": _fn(u32, "IsWindowVisible", wt.BOOL, wt.HWND),
        "IsWindowEnabled": _fn(u32, "IsWindowEnabled", wt.BOOL, wt.HWND),
        "GetWindow": _fn(u32, "GetWindow", wt.HWND, wt.HWND, wt.UINT),
        "GetWindowRect": _fn(u32, "GetWindowRect", wt.BOOL, wt.HWND, ctypes.POINTER(wt.RECT)),
    }
    try:
        api["GetThreadDescription"] = _fn(k32, "GetThreadDescription", ctypes.c_long, wt.HANDLE,
                                          ctypes.POINTER(ctypes.c_void_p))
        api["LocalFree"] = _fn(k32, "LocalFree", pointer, pointer)
    except AttributeError:  # before Windows 10 1607
        pass
    handle_of = _fn(k32, "GetModuleHandleW", wt.HMODULE, wt.LPCWSTR)
    address_of = _fn(k32, "GetProcAddress", pointer, wt.HMODULE, ctypes.c_char_p)
    api["resume_address"] = address_of(handle_of("kernel32"), b"ResumeThread")
    ole32 = handle_of("ole32")
    if ole32:  # lets the wait chain follow COM calls into other processes
        call_state, activation_state = address_of(ole32, b"CoGetCallState"), address_of(ole32, b"CoGetActivationState")
        if call_state and activation_state:
            _fn(adv, "RegisterWaitChainCOMCallback", None, pointer, pointer)(call_state, activation_state)
    api["x64"] = platform.machine().lower() in ("amd64", "x86_64")
    api["windows"] = windows_version()
    if ctypes.sizeof(Node) != 280:
        return False
    API.update(api)
    return True


def windows_version():
    """"build 26100.2605 (24H2)" from the registry (no edition, no owner names)."""
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows NT\CurrentVersion") as key:
            def value(name):
                try:
                    return str(winreg.QueryValueEx(key, name)[0])
                except OSError:
                    return ""
            build, ubr, display = value("CurrentBuild"), value("UBR"), value("DisplayVersion")
        return "build %s%s%s" % (build, "." + ubr if ubr else "", " (%s)" % display if display else "")
    except OSError:
        return ""


def open_thread(tid, access):
    return API["OpenThread"](access, False, tid)


