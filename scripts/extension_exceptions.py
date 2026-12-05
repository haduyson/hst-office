# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""Narrow, reviewed exceptions to the extension package rules of extension_content.check_content.

Each exception names the exact package file (and module) it covers; any other file, module or growth still fails.
tests/unit/test_extension_exceptions.py proves the neighbouring cases are still rejected.
"""
import re

# OOXML namespace URIs in ElementTree's Clark notation ("{http://schemas.openxmlformats.org/...}tag"): an XML name,
# never fetched. Only this host and only inside {...}; a bare https://schemas.openxmlformats.org/... still fails.
XML_NAMESPACE = re.compile(r"\{https?://schemas\.openxmlformats\.org/[^\s{}\"'<>]*\}")

# (package file, module) -> why the import is allowed. Reviewed for 1.0.6: each file calls local OS/office libraries
# through ctypes in this process only; none opens a socket, starts a process or sends data anywhere.
IMPORT_ALLOW = {
    # osl_getCommandArg of the office's own sal library: was this office started by a script (--headless, --accept)?
    ("python/hst_office/automation_start.py", "ctypes"):
        "reads the office's own command-line arguments through its sal library",
    # Hang capture (Windows): kernel32/advapi32/user32 entry points; the capture is scrubbed (error_report_filter),
    # stored in the local session marker and only shown in the next crash report, which the user sends by clicking.
    ("python/hst_office/hang_win32_api.py", "ctypes"):
        "loads the kernel32/advapi32/user32 entry points of the hang capture",
    ("python/hst_office/hang_capture_windows.py", "ctypes"):
        "wait chain, thread CPU time and window classes of the frozen main thread",
    ("python/hst_office/hang_native_stack_windows.py", "ctypes"):
        "suspends the frozen main thread for about 1 ms to copy its registers and stack",
}

# Package files over the 199-line limit, frozen at their 1.0.6 length (newline count + 1, as check_content counts):
# they may shrink, never grow. Split them in 1.0.7 (plans/261205-2010-hst-office-1-0-6/plan.md), then drop the entry.
LINE_CEILINGS = {
    "python/hst_office/dialog_on_screen.py": 296,
    "python/hst_office/dialogs.py": 249,
    "python/hst_office/dispatch.py": 211,
    "python/hst_office/excel_addin_calls_job.py": 205,
    "python/hst_office/number_words.py": 201,
    "python/hst_office/startup_prompts.py": 238,
    "python/hst_office/version_capture.py": 219,
    "python/hst_office/version_store.py": 202,
    "python/hst_office/wizard_nd30.py": 245,
}


def without_xml_namespaces(text):
    """`text` without the OOXML namespace URIs in Clark notation (they name XML elements, nothing is loaded)."""
    return XML_NAMESPACE.sub("{}", text)


def refused_imports(name, pattern, text):
    """Modules matched by `pattern` in package file `name` that IMPORT_ALLOW does not allow there."""
    return sorted({m.group(1) for m in pattern.finditer(text)} - {module for (path, module) in IMPORT_ALLOW
                                                                   if path == name})


def line_limit(name, default):
    """The line limit of package file `name`: its frozen ceiling, else `default`."""
    return LINE_CEILINGS.get(name, default)
