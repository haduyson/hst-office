# SPDX-License-Identifier: LicenseRef-HST-Proprietary
# Copyright (C) 2026 HASON TECH
"""Weekday and month names of a merged date field on an installed HST Office (item n of the 1.0.5 acceptance).

  check-mail-merge-date-names.py --instdir <office folder> --out <folder> [--port 2119]

A Word-made letter whose date fields use the pictures dddd, ddd, MMMM and MMM is merged with the list next to it,
through the same session and output code as the Trộn thư command. The merged text must carry the vi-VN names that
Word takes from Windows (the Windows vi-VN culture data: "Thứ Năm", "T5", "Tháng Ba", "Thg3"). Headless, so no
window is shown. Exit 1 when a check fails; evidence.json and the merged letter stay in --out.
Expectations are checked for Linux by tests/unit/test_mail_merge_date_names.py."""
import argparse
import contextlib
import datetime
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import mail_merge_word_samples as samples  # noqa: E402
from mail_merge_word_sample_lists import write_xlsx  # noqa: E402

LIST_FOLDER_IN_WORD = "C:\\Tron thu\\"  # where Word would have the list; the check only needs the name to match
# Recipients of the sample list (samples.ROWS, in order): the date column of each recipient.
DATES = [samples.ROWS[i][3] for i in range(3)]
PARAGRAPHS = (
    (("Thứ: ", None),
     (' MERGEFIELD Ngày_sinh \\@ "dddd" ', "«Ngày_sinh»"), (" | ", None),
     (' MERGEFIELD Ngày_sinh \\@ "ddd" ', "«Ngày_sinh»"), (" | ", None),
     (' MERGEFIELD Ngày_sinh \\@ "MMMM" ', "«Ngày_sinh»"), (" | ", None),
     (' MERGEFIELD Ngày_sinh \\@ "MMM" ', "«Ngày_sinh»")),
)
# Word's vi-VN names for the three sample dates: 1985-03-07 is a Thursday, 1990-12-25 a Tuesday, 2001-01-01 a Monday.
EXPECTED = [
    "Thứ: Thứ Năm | T5 | Tháng Ba | Thg3",
    "Thứ: Thứ Ba | T3 | Tháng Mười Hai | Thg12",
    "Thứ: Thứ Hai | T2 | Tháng Giêng | Thg1",
]


def load_check_module():
    """The runtime check of the mail merge (connect and column helpers), reused rather than copied."""
    spec = importlib.util.spec_from_file_location("check_mail_merge_word", os.path.join(HERE, "check-mail-merge-word.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run_checks(cmmw, ctx, out, expect):
    import uno
    from hst_office import mail_merge_output as output, mail_merge_session as sessions
    desktop = ctx.ServiceManager.createInstanceWithContext("com.sun.star.frame.Desktop", ctx)
    letter_dir = os.path.join(out, "thu")
    os.makedirs(letter_dir)
    source = LIST_FOLDER_IN_WORD + samples.XLSX
    write_xlsx(os.path.join(letter_dir, samples.XLSX))
    letter = os.path.join(letter_dir, "thu-ngay-thang-ten.docx")
    samples.write_docx(letter, source, paragraphs=PARAGRAPHS)
    wanted_list = os.path.join(letter_dir, samples.XLSX)

    # Not hidden: the office sends OnLoad (the reconnect job) only for a document loaded visibly.
    doc = desktop.loadComponentFromURL(uno.systemPathToFileUrl(letter), "_blank", 0, ())
    deadline = time.time() + 60
    found = cmmw.columns(doc)
    while "" in found.values() and time.time() < deadline:
        time.sleep(1)
        found = cmmw.columns(doc)
    session = sessions.get(doc)
    expect("open: connected to the list next to the letter", session.meta["source"], wanted_list)
    session.load(ctx)
    merged, count = output.run(ctx, doc, session, output.Request(output.EDIT, session.checked()))
    lines = [line for line in merged.Text.String.splitlines() if line.strip()]
    expect("merge: recipients", count, len(DATES))
    expect("merge: weekday and month names as Word (vi-VN)", lines, EXPECTED)
    merged.close(True)
    doc.close(True)


def office_profile(out, instdir):
    """Creates the profile (the office restarts itself once on a new profile) and returns (program folder, URL)."""
    program = os.path.join(instdir, "program")
    profile = os.path.join(out, "profile")
    os.makedirs(profile)
    url = "file:///" + profile.replace("\\", "/").lstrip("/")
    for _ in range(3):
        if subprocess.run([os.path.join(program, "soffice.bin"), "--headless", "--norestore", "--terminate_after_init",
                           f"-env:UserInstallation={url}"], env=clean_env(), timeout=300).returncode == 0:
            break
    return program, url


def clean_env():
    """The office's environment for a child process: no UNO or Python paths of this interpreter are inherited."""
    return {k: v for k, v in os.environ.items() if k not in ("URE_BOOTSTRAP", "UNO_PATH", "PYTHONHOME", "PYTHONPATH")}


def main():
    parser = argparse.ArgumentParser(description="Weekday and month names of a merged date field (item n).")
    parser.add_argument("--instdir", required=True, help="office folder (with program/ and share/extensions/)")
    parser.add_argument("--out", required=True)
    parser.add_argument("--port", type=int, default=2119, help="UNO port of this run; use a free one")
    args = parser.parse_args()
    out, instdir = os.path.abspath(args.out), os.path.abspath(args.instdir)
    sys.path.insert(0, os.path.join(instdir, "share", "extensions", "hst-vietnamese-tools", "python"))
    shutil.rmtree(out, ignore_errors=True)
    os.makedirs(out)
    program, url = office_profile(out, instdir)
    if os.path.exists(os.path.join(program, "uno.py")):
        sys.path.insert(0, program)
        os.environ["URE_BOOTSTRAP"] = "vnd.sun.star.pathname:" + os.path.join(program, "fundamental.ini")
    proc = subprocess.Popen([os.path.join(program, "soffice.exe"), "--headless", "--norestore", "--nologo",
                             f"-env:UserInstallation={url}",
                             f"--accept=socket,host=127.0.0.1,port={args.port};urp;"], env=clean_env())
    rows, failed = [], 0

    def expect(name, actual, wanted):
        nonlocal failed
        ok = actual == wanted
        failed += not ok
        rows.append({"check": name, "actual": actual, "expected": wanted, "status": "PASS" if ok else "FAIL"})
        print(f"{'PASS' if ok else 'FAIL'}  {name}: {actual!r}", flush=True)

    cmmw = load_check_module()
    try:
        ctx = cmmw.connect(args.port)
        run_checks(cmmw, ctx, out, expect)
        with contextlib.suppress(Exception):  # the bridge goes away with the office
            ctx.ServiceManager.createInstanceWithContext("com.sun.star.frame.Desktop", ctx).terminate()
    except Exception as error:  # noqa: BLE001 - recorded as a failed check
        import traceback
        traceback.print_exc()
        expect("run completed", f"{type(error).__name__}: {error}", "completed")
    finally:
        try:
            proc.wait(90)
        except subprocess.TimeoutExpired:
            proc.kill()
    with open(os.path.join(out, "evidence.json"), "w", encoding="utf-8") as handle:
        json.dump(rows, handle, ensure_ascii=False, indent=1)
    print(f"{len(rows) - failed}/{len(rows)} passed", flush=True)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
