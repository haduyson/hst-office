#!/usr/bin/env python3
"""Build the per-file authorship table (P-03) of HST Office at a given commit.

Read-only: reads git objects of the repo, a pristine LibreOffice tree and the
agent reports under plans/. Writes only the CSV and a JSON stats file given on
the command line. Never prints or stores file contents; only metadata.

Usage:
  python3 build-authorship-table.py --repo /home/office --commit af721b12 \
      --lo /data/hst-upstream/libreoffice-26.8.3.1-pristine \
      --reports /home/office/plans \
      --out authorship-v1.0.4.csv --stats stats.json --work <scratch dir>
"""
import argparse
import collections
import csv
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile

# ---------------------------------------------------------------- git helpers


def git(repo, *args, text=True):
    return subprocess.run(["git", "-C", repo, *args], check=True,
                          capture_output=True, text=text,
                          errors="replace" if text else None).stdout


def git_bytes(repo, *args):
    return subprocess.run(["git", "-C", repo, *args], check=True,
                          capture_output=True).stdout


# ---------------------------------------------------------------- patch parsing

HUNK_RE = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@")


def strip_path(p):
    p = p.split("\t")[0].strip()
    if p == "/dev/null":
        return None
    if p.startswith(("a/", "b/")):
        p = p[2:]
    return p


def split_patch(text):
    """Yield (old_path, new_path, section_text) per file diff, tracking hunk sizes."""
    lines = text.splitlines(keepends=True)
    i, n = 0, len(lines)
    while i < n:
        if lines[i].startswith("--- ") and i + 1 < n and lines[i + 1].startswith("+++ "):
            old = strip_path(lines[i][4:])
            new = strip_path(lines[i + 1][4:])
            start = i
            i += 2
            while i < n:
                m = HUNK_RE.match(lines[i])
                if not m:
                    break
                old_left = int(m.group(2)) if m.group(2) is not None else 1
                new_left = int(m.group(4)) if m.group(4) is not None else 1
                i += 1
                while i < n and (old_left > 0 or new_left > 0):
                    c = lines[i][:1]
                    if c == " ":
                        old_left -= 1
                        new_left -= 1
                    elif c == "-":
                        old_left -= 1
                    elif c == "+":
                        new_left -= 1
                    elif c == "\\":
                        pass
                    elif lines[i] in ("\n", "\r\n"):  # blank context line
                        old_left -= 1
                        new_left -= 1
                    else:
                        break
                    i += 1
                while i < n and lines[i].startswith("\\"):
                    i += 1
            yield old, new, "".join(lines[start:i])
        else:
            i += 1


def series_list(repo, commit):
    s = git(repo, "show", f"{commit}:patches/libreoffice/series")
    out = []
    for line in s.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        out.append(line.split()[0])
    return out


def new_files_from_series(repo, commit, work):
    """Return dict path -> info for files created by series patches and still
    present after the whole series; reconstruct their final content in work/lo-new."""
    series = series_list(repo, commit)
    created = collections.OrderedDict()   # path -> creating patch
    touched_by = collections.defaultdict(list)
    deleted = {}
    sparse = os.path.join(work, "lo-new")
    os.makedirs(sparse, exist_ok=True)
    failures = []
    for name in series:
        text = git(repo, "show", f"{commit}:patches/libreoffice/{name}")
        for old, new, section in split_patch(text):
            path = new or old
            if old is None and new is not None:
                if new in created and new not in deleted:
                    failures.append((name, new, "tao-lai-tep-da-co"))
                created[new] = name
                deleted.pop(new, None)
                target = os.path.join(sparse, new)
                if os.path.exists(target):
                    os.remove(target)
            elif new is None and old in created:
                deleted[old] = name
            elif path in created and path not in deleted:
                touched_by[path].append(name)
            else:
                continue
            r = subprocess.run(["patch", "-p1", "-d", sparse, "-s", "-f", "--no-backup-if-mismatch",
                                "-r", "-"], input=section, text=True, capture_output=True)
            if r.returncode != 0:
                failures.append((name, path, "patch-loi"))
    result = collections.OrderedDict()
    for path, patch in created.items():
        if path in deleted:
            continue
        result[path] = {"patch": patch, "later": touched_by.get(path, [])}
    return result, deleted, failures, len(series)


# ---------------------------------------------------------------- history dates


def patch_creation_dates(repo, commit):
    """path -> (date, hash) of the first commit whose patches/ diff added a
    '+++ b/<path>' line right after '--- /dev/null'; also any '+++ b/<path>'."""
    proc = subprocess.Popen(["git", "-C", repo, "log", "-p", "--reverse", "--no-renames",
                             "--format=@@C %H %ad", "--date=short", commit, "--", "patches"],
                            stdout=subprocess.PIPE, text=True, errors="replace")
    first_create, first_any = {}, {}
    cur = None
    prev_added = ""
    for line in proc.stdout:
        if line.startswith("@@C "):
            _, h, d = line.split()
            cur = (d, h)
            prev_added = ""
            continue
        if line.startswith("+") and not line.startswith("+++ "):
            body = line[1:]
            if body.startswith("+++ "):
                p = strip_path(body[4:].rstrip("\n"))
                if p:
                    first_any.setdefault(p, cur)
                    if prev_added.startswith("--- /dev/null"):
                        first_create.setdefault(p, cur)
            prev_added = body
        else:
            prev_added = ""
    proc.wait()
    return first_create, first_any


def repo_add_dates(repo, commit):
    out = git(repo, "log", "--reverse", "--no-renames", "--diff-filter=A", "--name-only",
              "--format=@@C %H %ad", "--date=short", commit)
    res, cur = {}, None
    for line in out.splitlines():
        if line.startswith("@@C "):
            _, h, d = line.split()
            cur = (d, h)
        elif line.strip():
            res.setdefault(line.strip(), cur)
    return res


def codex_branch_commits(repo, commit):
    """Commits reachable only through merges of codex/* branches."""
    out = git(repo, "log", "--merges", "--format=%H %P%x09%s", commit)
    res = {}
    for line in out.splitlines():
        head, subj = line.split("\t", 1)
        m = re.search(r"\b(codex/[\w.\-/]+)", subj)
        if not m:
            continue
        parts = head.split()
        if len(parts) < 3:
            continue
        for h in git(repo, "rev-list", f"{parts[1]}..{parts[2]}").split():
            res.setdefault(h, m.group(1).rstrip("'"))
    return res


# ---------------------------------------------------------------- reports

AGENT_REPORT_RE = re.compile(
    r"^(fullstack-developer|fullstack|debugger|opus|codex|fable52|ui-ux-designer|"
    r"general-purpose|docs-manager)[-_]")
TOKEN_RE = re.compile(r"[A-Za-z0-9_.@+\-/]+")


def report_index(reports_dir, tree_reports):
    """suffix-token -> sorted list of agent report names that mention it.
    Reports whose name says review/audit are excluded (they do not write code)."""
    idx = collections.defaultdict(set)
    used = []
    seen = set()

    def add(name, text):
        if not AGENT_REPORT_RE.match(name) or re.search(r"review|audit", name):
            return
        if name in seen:
            return
        seen.add(name)
        used.append(name)
        for tok in set(TOKEN_RE.findall(text)):
            tok = tok.strip("./-")
            if "." not in tok and "/" not in tok:
                continue
            parts = tok.split("/")
            for k in range(len(parts)):
                suf = "/".join(parts[k:])
                if suf:
                    idx[suf].add(name)

    for name, text in tree_reports:
        add(name, text)
    if reports_dir and os.path.isdir(reports_dir):
        for root, _dirs, files in os.walk(reports_dir):
            if "reports" not in root.split(os.sep):
                continue
            for f in files:
                if not f.endswith((".md", ".txt")):
                    continue
                try:
                    with open(os.path.join(root, f), encoding="utf-8", errors="replace") as fh:
                        add(f, fh.read())
                except OSError:
                    pass
    return idx, used


# ---------------------------------------------------------------- LibreOffice comparison

TEXT_EXT = {".cxx", ".hxx", ".h", ".c", ".cpp", ".hrc", ".ui", ".xml", ".xcu", ".xcs", ".mk",
            ".idl", ".py", ".svg", ".css", ".html", ".js", ".sh", ".txt", ".json", ".src",
            ".xcd", ".xdl", ".xba", ".bas", ".scp", ".desktop", ".def", ".md", ".fods", ".fodt",
            ".rtf", ".conf", ".pl", ".ps1", ".mm", ".m", ".java", ".po", ".pot", ".jsonl",
            ".b64", ".inc", ".component", ".xsl", ".yml", ".yaml"}
BIN_EXT = {".png", ".jpg", ".jpeg", ".gif", ".bmp", ".ico", ".icns", ".webp", ".ttf", ".otf",
           ".pdf", ".odt", ".ods", ".odp", ".ott", ".ots", ".otp", ".odg", ".zip", ".rdb"}
LICENSE_LINE = re.compile(r"mozilla|license|licen[cs]e|copyright|spdx|libreoffice project|"
                          r"mpl/2\.0|apache software|gnu (lesser )?general", re.I)
MIN_LINE = 10
BOILER_DF = 25
MASS_REPORT_FILES = 150


def norm_lines(data):
    out = set()
    for raw in data.splitlines():
        s = " ".join(raw.split())
        if len(s) < MIN_LINE or LICENSE_LINE.search(s):
            continue
        out.add(hashlib.blake2b(s.encode("utf-8", "replace"), digest_size=8).digest())
    return out


def ext_of(path):
    b = os.path.basename(path)
    return os.path.splitext(b)[1].lower()


def lo_compare(lo_root, hst_text, hst_bin_sha):
    """hst_text: key -> set(line hashes); hst_bin_sha: key -> sha1.
    Returns (best_match, exact_bin, basename_index)."""
    inv = collections.defaultdict(list)
    for k, hs in hst_text.items():
        for h in hs:
            inv[h].append(k)
    want_sha = collections.defaultdict(list)
    for k, sha in hst_bin_sha.items():
        want_sha[sha].append(k)
    df = collections.Counter()
    lo_matches = []
    exact = collections.defaultdict(list)
    by_name = collections.defaultdict(list)
    for root, dirs, files in os.walk(lo_root):
        dirs[:] = [d for d in dirs if d not in (".git", "workdir", "instdir")]
        for f in files:
            full = os.path.join(root, f)
            rel = os.path.relpath(full, lo_root)
            by_name[f].append(rel)
            e = ext_of(f)
            try:
                if e in BIN_EXT or e == ".svg":
                    with open(full, "rb") as fh:
                        raw = fh.read()
                    sha = hashlib.sha1(raw).hexdigest()
                    if sha in want_sha:
                        for k in want_sha[sha]:
                            exact[k].append(rel)
                    if e != ".svg":
                        continue
                    data = raw.decode("utf-8", "replace")
                elif e in TEXT_EXT or not e:
                    if os.path.getsize(full) > 4_000_000:
                        continue
                    with open(full, encoding="utf-8", errors="replace") as fh:
                        data = fh.read()
                else:
                    continue
            except OSError:
                continue
            hs = norm_lines(data)
            m = [h for h in hs if h in inv]
            if m:
                for h in m:
                    df[h] += 1
                lo_matches.append((rel, m))
    cnt = collections.defaultdict(collections.Counter)
    for rel, m in lo_matches:
        for h in m:
            if df[h] > BOILER_DF:
                continue
            for k in inv[h]:
                cnt[k][rel] += 1
    best = {}
    for k, hs in hst_text.items():
        informative = [h for h in hs if df.get(h, 0) <= BOILER_DF]
        denom = len(informative)
        if denom < 5 or not cnt.get(k):
            best[k] = (None, 0.0, denom)
            continue
        rel, c = cnt[k].most_common(1)[0]
        best[k] = (rel, c / denom, denom)
    return best, exact, by_name


# ---------------------------------------------------------------- classification

IMG = {".png", ".jpg", ".jpeg", ".gif", ".bmp", ".ico", ".icns", ".webp", ".svg"}
CODE = {".py", ".cxx", ".hxx", ".cpp", ".h", ".c", ".mm", ".m", ".java", ".js", ".mjs", ".ts",
        ".sh", ".ps1", ".bat", ".cmd", ".mk", ".idl", ".rs", ".pl", ".pm", ".bas", ".xba",
        ".vbs", ".applescript", ".inc", ".def", ".scp", ".nsi", ".ps", ".awk", ".sed", ".1"}
CONF = {".xcu", ".xcs", ".xcd", ".conf", ".desktop", ".plist", ".yml", ".yaml", ".toml",
        ".ini", ".cfg", ".lock", ".reg", ".mobileconfig", ".component", ".manifest", ".entitlements",
        ".gitignore", ".gitattributes", ".service", ".spec", ".list"}
DOC = {".md", ".rst", ".html", ".htm", ".css", ".adoc"}


def classify_type(path):
    b = os.path.basename(path)
    e = ext_of(path)
    p = path.lower()
    if e in IMG:
        return "anh"
    if e == ".ui" or e == ".xdl" or (e == ".xml" and ("/uiconfig/" in p and any(
            s in p for s in ("/menubar/", "/toolbar/", "/popupmenu/", "/statusbar/", "/notebookbar")))):
        return "giao-dien-ui"
    if e in (".po", ".pot", ".hrc", ".properties") or p.startswith("l10n/") and e in (".jsonl", ".json") \
            or "/locales/" in p or (e == ".jsonl" and "l10n" in p):
        return "chuoi"
    if b in ("Makefile", "Dockerfile", "configure.ac") or e in CODE:
        return "ma"
    if p.startswith(".github/") or p.startswith("build-config/") or e in CONF or b in (
            "VERSION", ".gitignore", ".gitattributes") or b.startswith("requirements") or (
            e == ".json" and (p.startswith("upstream/") or p.startswith("config/"))) or (
            e == ".xml" and ("manifest" in b or "description" in b or "/registry/" in p)):
        return "cau-hinh"
    if e in DOC or b.upper().startswith(("LICENSE", "NOTICE", "README", "COPYING")) or (
            e == ".txt" and ("licen" in b.lower() or "ofl" in b.lower())):
        return "tai-lieu"
    return "du-lieu"


SPDX_RE = re.compile(r"SPDX-License-Identifier:\s*([A-Za-z0-9.+\-() ]+?)\s*(?:-->|\*/|$)", re.M)
COPY_RE = re.compile(r"Copyright\s*(?:\(C\)|©)?\s*([0-9\-–, ]*)\s*([^\n*<>]{0,60})", re.I)


def header_info(data):
    head = "\n".join(data.splitlines()[:40])
    marks = []
    m = SPDX_RE.search(head)
    if m:
        marks.append("SPDX:" + m.group(1).strip())
    lo_hdr = bool(re.search(r"This file is part of the LibreOffice project", head))
    flat = " ".join(re.sub(r"[#*/;\-]+", " ", head).split())
    mpl = "This Source Code Form is subject to the terms of the Mozilla Public License" in flat
    if lo_hdr:
        marks.append("header-LibreOffice-project")
    if mpl and not any("MPL" in x for x in marks):
        marks.append("MPL-2.0")
    m = COPY_RE.search(head)
    if m and not lo_hdr:
        who = m.group(2).strip()
        if re.search(r"HASON|Hà Sơn|Ha Son|HST", who, re.I):
            marks.append("Copyright HASON TECH")
        elif who:
            marks.append("Copyright khac:" + re.sub(r"[^\w .&-]", "", who)[:40].strip())
    return ";".join(marks) if marks else "khong-co", lo_hdr, mpl


UNO_RE = re.compile(r"^\s*(import uno\b|from com\.sun\.star|import unohelper)|com\.sun\.star\.|"
                    r"\bXComponentContext\b|\bcppu::|\bcomphelper::|\bvcl/|\bsfx2/|\bsvx/", re.M)
LOBUILD_RE = re.compile(r"\bsoffice\b|\binstdir\b|patches/libreoffice|\bgbuild\b|officecfg|"
                        r"\bautogen\.sh\b|upstream/libreoffice|\bLibreOffice\b", re.I)


def coupling(data):
    return len(UNO_RE.findall(data)), len(LOBUILD_RE.findall(data))


# ---------------------------------------------------------------- path provenance rules
# (path regex, author value, note) — each note cites the document in the repo at the commit.

RULES = [
    (r"^extensions/hst-vietnamese-tools/banners/fonts/(BeVietnamPro-.*\.ttf|OFL\.txt)$",
     "ben-thu-ba:Be Vietnam Pro+OFL-1.1", "THIRD_PARTY_NOTICES.md; assets/banners/SOURCES.md"),
    (r"^(assets/brand/source/hasontech-logo-original\.png|extensions/hst-vietnamese-tools/banners/logos/hasontech\.png)$",
     "nhan-vien-HST", "logo HASON TECH do chủ dự án cung cấp (docs/BRAND.md; banners/SOURCES.md)"),
    (r"^assets/brand/(hst-office-mark|hst-office-logo)\.png$",
     "nhan-vien-HST", "dẫn xuất tự động từ logo chủ dự án cung cấp; phần chữ do script vẽ (docs/BRAND.md)"),
    (r"^extensions/hst-vietnamese-tools/banners/logos/(aios|echatbot|echatbot-chibi|espace|hst-seo|ai-de-lam-mark)\.png$",
     "chua-ro", "logo/linh vật sản phẩm HASON TECH lấy từ website sản phẩm; người vẽ không ghi (banners/SOURCES.md)"),
    (r"^extensions/hst-vietnamese-tools/banners/logos/hst-post",
     "chua-ro", "dẫn xuất theo yêu cầu chủ dự án từ logo HASON TECH; công cụ dựng không ghi (banners/SOURCES.md)"),
    (r"^branding/icons/app/",
     "tac-tu-AI", "Codex CLI gpt-6-astra vẽ SVG 2026-10-30 (branding/icons/app/README.md)"),
    (r"^(branding/windows/installer/source/|branding/windows/installer/(Banner|Image)\.bmp|branding/windows/installer/hst-installer-)",
     "tac-tu-AI", "Codex gpt-6-astra sinh nền và script ghép (branding/windows/installer/README.md)"),
    (r"^assets/marketing/bg-",
     "tac-tu-AI", "ảnh nền do công cụ image_gen sinh (assets/marketing/README.md)"),
    (r"^icon-themes-src/hst-modern/(glyphs/stage-frame/|metadata/frame-provenance\.json)",
     "tac-tu-AI", "gpt-6.2-astra qua codex exec vẽ 2026-11-20 (icon-themes-src/hst/metadata/provenance.json)"),
    (r"^icon-themes-src/hst-classic/(light|dark)/",
     "ben-thu-ba:Colibre (LibreOffice)+CC0-1.0", "chữ A và đường nền là path Colibre, cục tẩy là hình HST CC-BY-4.0 (icon-themes-src/hst-classic/README.md)"),
    (r"^assets/templates/presnt-thumbnails/",
     "ben-thu-ba:tác giả nền trình chiếu LibreOffice+theo từng nền (CC BY-SA 4.0 với 5 nền; còn lại theo LO)",
     "ảnh thu nhỏ render từ nền trình chiếu đi cùng LibreOffice (THIRD_PARTY_NOTICES.md)"),
    (r"^data/vietnamese/encoding-maps\.json$",
     "ben-thu-ba:vietunicode.sourceforge.net + Wikipedia VNI + glibc TCVN5712-1+chưa ghi giấy phép (dữ kiện)",
     "docs/ENCODING_SOURCES.md: chỉ ánh xạ mã ký tự, cần rà soát pháp lý"),
    (r"^extensions/hst-vietnamese-tools/help/[^/]+\.(html|css)$",
     "tac-tu-AI", "Hướng dẫn biên soạn bởi Codex theo brief (docs/user-guide/codex-brief.md, codex-notes.md)"),
    (r"^docs/user-guide/codex-",
     "tac-tu-AI", "brief/ghi chú cho Codex biên soạn hướng dẫn"),
    (r"^LICENSES/presentation-backgrounds\.md$",
     "ben-thu-ba:tác giả nền trình chiếu LibreOffice+CC BY-SA 4.0", "mô tả gốc giữ nguyên văn"),
    (r"^data/hst/RPM-GPG-KEY-hasontech$",
     "chua-ro", "khóa công khai ký gói của HASON TECH"),
]
RULES = [(re.compile(a), b, c) for a, b, c in RULES]

LO_DATA_RULES = [
    (re.compile(r"^icon-themes-src/hst/metadata/upstream-(paths\.json|links\.txt)$"),
     "co:tên tài nguyên và alias icon Colibre của LibreOffice (LICENSE.md của bộ icon)"),
    (re.compile(r"^icon-themes-src/hst-classic/(light|dark)/"),
     "co:path Colibre của LibreOffice (CC0) ghép hình HST"),
    (re.compile(r"^assets/templates/presnt-thumbnails/"),
     "co:ảnh render từ nền trình chiếu LibreOffice"),
    (re.compile(r"^l10n/vi/[^/]+\.jsonl$|^l10n/vi-overrides\.jsonl$"),
     "co:khóa msgctxt/msgid là chuỗi gốc LibreOffice; HST chỉ viết msgstr"),
    (re.compile(r"^l10n/vi-tipoftheday/"),
     "co:thay ảnh mẹo-trong-ngày cùng tên của LibreOffice"),
    (re.compile(r"^LICENSES/presentation-backgrounds\.md$"),
     "co:mô tả gốc của nền trình chiếu LibreOffice"),
]

# repo-level scope: top-level entries in the table and why others are left out
INCLUDE_TOP = ["extensions/hst-vietnamese-tools", "assets", "branding", "data", "scripts",
               "build-config", "config", "tests", "l10n", "icon-themes-src", "templates",
               "tools", "upstream", ".github", "docs", "VERSION", "README.md", "LICENSE",
               "NOTICE.md", "THIRD_PARTY_NOTICES.md", "requirements-templates.txt",
               "requirements-templates.lock", ".gitignore", ".gitattributes",
               "LICENSES/presentation-backgrounds.md", "LICENSES/historical/README.md"]
EXCLUDE_NOTE = {
    "patches": "đã tách theo từng tệp mới do patch tạo (phần 1); bản thân tệp .patch chủ yếu sửa mã LO",
    "website": "chỉ ghi tổng theo thư mục trong plan.md",
    "plans": "hồ sơ quá trình (kế hoạch, báo cáo), không phải tài sản sản phẩm",
    "LICENSES": "văn bản giấy phép của bên thứ ba và lịch sử AGPL, không phải tác phẩm HST",
}


def in_scope(path):
    for t in INCLUDE_TOP:
        if path == t or path.startswith(t + "/"):
            return True
    return False


# ---------------------------------------------------------------- main


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--commit", required=True)
    ap.add_argument("--lo", required=True, help="pristine LibreOffice source tree")
    ap.add_argument("--reports", default=None, help="plans/ dir with agent reports (read-only)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--stats", required=True)
    ap.add_argument("--work", default=None)
    a = ap.parse_args()
    repo, commit = a.repo, git(a.repo, "rev-parse", a.commit).strip()
    work = a.work or tempfile.mkdtemp(prefix="p03-")
    os.makedirs(work, exist_ok=True)

    print("[1] series patches -> new files", file=sys.stderr)
    newfiles, deleted, failures, nseries = new_files_from_series(repo, commit, work)
    sparse = os.path.join(work, "lo-new")

    print("[2] history", file=sys.stderr)
    first_create, first_any = patch_creation_dates(repo, commit)
    add_dates = repo_add_dates(repo, commit)
    codex = codex_branch_commits(repo, commit)

    print("[3] reports", file=sys.stderr)
    tree_reports = []
    for p in git(repo, "ls-tree", "-r", "--name-only", commit, "plans").splitlines():
        if "/reports/" in p and p.endswith((".md", ".txt")):
            tree_reports.append((os.path.basename(p), git(repo, "show", f"{commit}:{p}")))
    ridx, used_reports = report_index(a.reports, tree_reports)

    print("[4] collect rows", file=sys.stderr)
    all_paths = git(repo, "ls-tree", "-r", "--name-only", commit).splitlines()
    repo_paths = [p for p in all_paths if in_scope(p)]
    website = collections.Counter()
    for p in all_paths:
        if p.startswith("website/"):
            parts = p.split("/")
            website["/".join(parts[:3]) if len(parts) > 3 else "/".join(parts[:2])] += 1

    items = []  # (key, path, source, bytes)
    for path, info in newfiles.items():
        fp = os.path.join(sparse, path)
        data = open(fp, "rb").read() if os.path.exists(fp) else b""
        items.append(("P:" + path, path, info["patch"], data))
    for path in repo_paths:
        data = git_bytes(repo, "show", f"{commit}:{path}")
        items.append(("R:" + path, path, "repo", data))

    hst_text, hst_bin = {}, {}
    decoded = {}
    for key, path, _src, data in items:
        e = ext_of(path)
        hst_bin[key] = hashlib.sha1(data).hexdigest()
        if e in BIN_EXT or b"\0" in data[:4096]:
            continue
        txt = data.decode("utf-8", "replace")
        decoded[key] = txt
        hst_text[key] = norm_lines(txt)

    print("[5] compare with LibreOffice tree", file=sys.stderr)
    best, exact, by_name = lo_compare(a.lo, hst_text, hst_bin)

    basenames = collections.Counter(os.path.basename(p) for _k, p, _s, _d in items)

    # Agent reports that mention a file are evidence the agent wrote or changed it.
    # Reports that touch very many files (mass relicensing, inventories) are dropped:
    # mentioning a file there does not show who wrote it.
    rep_of = {}
    rep_hits = collections.Counter()
    for key, path, src, _d in items:
        b = os.path.basename(path)
        reps = set()
        if path in ridx:
            reps |= ridx[path]
        if src != "repo" and src in ridx:
            reps |= ridx[src]
        if basenames[b] == 1 and len(b) >= 10 and not by_name.get(b) and b in ridx \
                and b not in ("plan.md", "README.md", "SOURCES.md", "__init__.py"):
            reps |= ridx[b]
        rep_of[key] = reps
        rep_hits.update(reps)
    mass_reports = {r for r, n in rep_hits.items() if n > MASS_REPORT_FILES or "relicense" in r}

    rows = []
    for key, path, src, data in items:
        b = os.path.basename(path)
        e = ext_of(path)
        loai = classify_type(path)
        txt = decoded.get(key)
        notes = []
        # header
        if txt is not None:
            spdx, lo_hdr, mpl = header_info(txt)
        else:
            spdx, lo_hdr, mpl = "khong-ap-dung (nhi-phan)", False, False
        # date
        if src == "repo":
            d = add_dates.get(path)
        else:
            d = first_create.get(path) or first_any.get(path)
            if not first_create.get(path) and d:
                notes.append("ngày lấy từ lần đầu '+++ b/' (không thấy hunk /dev/null trong lịch sử)")
        date, chash = (d if d else ("", ""))
        # LibreOffice mixing
        lan = None
        for rx, why in LO_DATA_RULES:
            if rx.search(path):
                lan = why
        rel, ratio, denom = best.get(key, (None, 0.0, 0))
        same_name = [r for r in by_name.get(b, []) if ext_of(r) == e] if b not in (
            "README.md", "Makefile", "__init__.py", "LICENSE", "index.html", "style.css") else []
        if exact.get(key):
            lan = lan or f"co:trùng byte với tệp LO {exact[key][0]}"
        if lo_hdr or mpl:
            hdr = "co:header MPL" + ("+dòng 'part of the LibreOffice project'" if lo_hdr else "")
            if rel and ratio >= 0.2:
                hdr += f"; giống {ratio:.0%} dòng với {rel}"
            else:
                hdr += "; nội dung không giống tệp LO nào (<20% dòng), có thể HST viết mới dùng header MPL"
            lan = lan or hdr
        if rel and ratio >= 0.5:
            lan = lan or f"co:giống {ratio:.0%} dòng với {rel}"
        if loai == "giao-dien-ui" and src != "repo" and e == ".ui" and (
                "notebookbar" in path.lower() or (rel and "notebookbar" in rel and ratio >= 0.2)):
            lan = lan or "co:.ui ribbon dựng từ .ui notebookbar của LO" + (
                f" (giống {ratio:.0%} {rel})" if rel else "")
        if not lan and rel and ratio >= 0.2:
            notes.append(f"trùng một phần {ratio:.0%} dòng với LO {rel}")
        if same_name and not (lan or "").startswith("co"):
            if e in BIN_EXT or e in IMG and not exact.get(key):
                notes.append(f"trùng tên tệp LO {same_name[0]} (tệp thay thế, byte khác)")
            elif ratio < 0.2:
                notes.append(f"trùng tên tệp LO {same_name[0]} nhưng nội dung khác (<20% dòng)")
        if txt is not None and denom < 5 and not lan:
            notes.append("quá ít dòng để so nội dung")
        lan = lan or "khong"
        lan_co = lan.startswith("co")

        # author
        author = None
        for rx, val, why in RULES:
            if rx.search(path):
                author, _ = val, notes.append(why)
                break
        if author is None and lan_co and (exact.get(key) or (rel and ratio >= 0.8)):
            author = "ben-thu-ba:LibreOffice+MPL-2.0"
            notes.append("phần lớn là mã/tài nguyên LO; phần sửa của HST xem cột nguon")
        evid = []
        if chash and chash in codex:
            evid.append(f"commit {chash[:8]} trên nhánh {codex[chash]}")
        reps = rep_of[key] - mass_reports
        if reps:
            rs = sorted(reps)
            evid.append("báo cáo tác tử: " + ", ".join(rs[:2]) + (f" (+{len(rs) - 2})" if len(rs) > 2 else ""))
        if author is None:
            author = "tac-tu-AI" if evid else "chua-ro"
        if evid:
            notes.append("; ".join(evid))

        # proposal
        uno, lob = coupling(txt) if txt is not None else (0, 0)
        top = path.split("/")[0]
        if lan_co:
            prop = "can-viet-lai"
        elif src != "repo":
            prop = "co" if loai in ("anh", "du-lieu", "tai-lieu") and e not in (".fods", ".fodt") else "can-viet-lai"
            if e in (".fods", ".fodt", ".rtf", ".pdf"):
                prop = "co"
        elif top in ("scripts", "tests", "tools", "upstream", ".github", "build-config", "config"):
            prop = "khong" if (uno or lob) else "co"
            if path.startswith("scripts/brand/") or path.startswith("scripts/templates/"):
                prop = "can-viet-lai" if uno else "co"
        elif top == "extensions":
            prop = "can-viet-lai" if (uno or e in (".xcu", ".xcs", ".xdl", ".idl", ".rdb", ".xcd", ".component")
                                       or b in ("manifest.xml", "description.xml", "Addons.xcu")) else "co"
        elif top == "docs":
            prop = "khong" if lob >= 3 else "co"
        elif top in ("icon-themes-src",):
            prop = "khong" if (loai == "ma" and lob) else "co"
        elif loai in ("cau-hinh",) and lob:
            prop = "khong"
        else:
            prop = "co"
        if uno and prop == "co":
            prop = "can-viet-lai"
        if src != "repo":
            info = newfiles[path]
            if info["later"]:
                notes.append(f"được sửa thêm bởi {len(info['later'])} patch sau")
        rows.append({
            "path": path, "nguon": src, "loai": loai, "nguoi_viet_hoac_nguon": author,
            "ngay_tao_git": date, "spdx_header": spdx, "lan_libreoffice": lan,
            "de_xuat_lo_moi": prop, "ghi_chu": " | ".join(dict.fromkeys(notes)),
        })

    cols = ["path", "nguon", "loai", "nguoi_viet_hoac_nguon", "ngay_tao_git", "spdx_header",
            "lan_libreoffice", "de_xuat_lo_moi", "ghi_chu"]
    with open(a.out, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)

    def tally(rs, f):
        c = collections.Counter()
        for r in rs:
            v = r[f]
            if f == "nguoi_viet_hoac_nguon" and v.startswith("ben-thu-ba"):
                v = "ben-thu-ba"
            if f == "lan_libreoffice":
                v = "co" if v.startswith("co") else "khong"
            c[v] += 1
        return dict(c.most_common())

    groups = {"patch": [r for r in rows if r["nguon"] != "repo"],
              "repo": [r for r in rows if r["nguon"] == "repo"], "tong": rows}
    stats = {"commit": commit, "series_patches": nseries, "new_files_created": len(newfiles) + len(deleted),
             "new_files_deleted_later": sorted(deleted), "new_files_final": len(newfiles),
             "patch_apply_failures": failures, "agent_reports_used": len(used_reports), "mass_reports_dropped": {r: rep_hits[r] for r in sorted(mass_reports)},
             "website_by_dir": dict(sorted(website.items())), "website_total": sum(website.values()),
             "excluded_top": EXCLUDE_NOTE}
    for g, rs in groups.items():
        stats[g] = {"n": len(rs)}
        for f in ("loai", "nguoi_viet_hoac_nguon", "lan_libreoffice", "de_xuat_lo_moi"):
            stats[g][f] = tally(rs, f)
        stats[g]["thuan_HST"] = sum(1 for r in rs if r["lan_libreoffice"] == "khong"
                                    and not r["nguoi_viet_hoac_nguon"].startswith("ben-thu-ba"))
    with open(a.stats, "w", encoding="utf-8") as fh:
        json.dump(stats, fh, ensure_ascii=False, indent=1)
    print(json.dumps({k: stats[k] for k in ("new_files_final", "patch_apply_failures")}, ensure_ascii=False),
          file=sys.stderr)


if __name__ == "__main__":
    main()
