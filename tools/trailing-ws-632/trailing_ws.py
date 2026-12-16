#!/usr/bin/env python3
"""Offline trailing-whitespace scanner, stdlib-only. Inputs are data only.

Reports lines ending with space/tab (and, with --check-tabs,
any tab character) with file, line number and kind.
Exit: 0 clean, 1 findings, 2 usage / unreadable input.
"""
import json, sys
from pathlib import Path
__all__ = ["check_text", "check_file", "scan_text", "scan_file", "scan_dir", "scan", "main"]
DEFAULT_EXTS = {".py", ".js", ".mjs", ".ts", ".tsx", ".jsx", ".java", ".c", ".h", ".cpp", ".go", ".rs", ".rb", ".sh", ".md", ".txt", ".html", ".css", ".sql", ".yaml", ".yml", ".toml", ".json"}
_SKIP_DIRS = {".git", "__pycache__", ".hg", ".svn", "node_modules"}

def scan_text(text, filename="", check_tabs=False):
    problems = []
    findings = []
    if isinstance(text, bytes):
        try:
            text = text.decode("utf-8")
        except UnicodeDecodeError as exc:
            return {"ok": False, "found": False, "count": 0, "findings": [], "problems": ["not valid UTF-8: %s" % exc], "files": [filename] if filename else [], "file": filename, "by_kind": {}}
    by_kind = {}
    for lineno, line in enumerate(str(text).splitlines(), 1):
        stripped = line.rstrip(" \t")
        trailing = line[len(stripped):]
        if trailing:
            kind = "tab" if "\t" in trailing else "space"
            by_kind[kind] = by_kind.get(kind, 0) + 1
            findings.append({"file": filename, "path": filename, "line": lineno, "lineno": lineno, "kind": kind, "trailing": trailing, "text": line})
        if check_tabs and "\t" in stripped:
            by_kind["tab"] = by_kind.get("tab", 0) + 1
            findings.append({"file": filename, "path": filename, "line": lineno, "lineno": lineno, "kind": "tab", "trailing": "", "text": line})
    return {"ok": not problems, "found": bool(findings), "count": len(findings), "findings": findings, "problems": problems, "files": [filename] if filename else [], "file": filename, "by_kind": by_kind}

def check_text(text, filename="", check_tabs=False):
    return scan_text(text, filename=filename, check_tabs=check_tabs)

def scan_file(path, check_tabs=False):
    p = Path(path)
    try:
        data = p.read_bytes()
    except OSError as exc:
        return {"ok": False, "found": False, "count": 0, "findings": [], "problems": ["unreadable input: %s" % exc], "files": [], "file": str(path), "by_kind": {}}
    rep = scan_text(data, filename=str(path), check_tabs=check_tabs)
    rep["file"] = str(path)
    return rep

def check_file(path, check_tabs=False):
    return scan_file(path, check_tabs=check_tabs)

def _ext_set(exts):
    if exts is None:
        return set(DEFAULT_EXTS)
    if isinstance(exts, str):
        exts = [p.strip() for p in exts.split(",") if p.strip()]
    out = set()
    for e in exts:
        e = str(e).strip().lower()
        if e:
            out.add(e if e.startswith(".") else "." + e)
    return out

def scan_dir(path, check_tabs=False, exts=None):
    root = Path(path)
    wanted = _ext_set(exts)
    findings, problems, files, by_kind = [], [], [], {}
    if not root.is_dir():
        return {"ok": False, "found": False, "count": 0, "findings": [], "problems": ["unreadable input: %s" % path], "files": [], "file": str(path), "by_kind": {}}
    for p in sorted(root.rglob("*")):
        if any(part in _SKIP_DIRS for part in p.relative_to(root).parts[:-1]):
            continue
        if not p.is_file():
            continue
        if wanted and p.suffix.lower() not in wanted:
            continue
        rep = scan_file(str(p), check_tabs=check_tabs)
        problems.extend(rep["problems"])
        if rep["problems"]:
            continue
        files.append(str(p))
        findings.extend(rep["findings"])
        for k, v in rep["by_kind"].items():
            by_kind[k] = by_kind.get(k, 0) + v
    return {"ok": not problems, "found": bool(findings), "count": len(findings), "findings": findings, "problems": problems, "files": files, "file": str(path), "by_kind": by_kind}

def scan(path, check_tabs=False, exts=None):
    p = Path(path)
    if p.is_dir():
        return scan_dir(path, check_tabs=check_tabs, exts=exts)
    return scan_file(path, check_tabs=check_tabs)

def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    fmt, pos, exts = "text", [], None
    check_tabs = False
    i = 0
    while i < len(argv):
        a = argv[i]
        if a in ("-h", "--help"):
            print("usage: trailing_ws.py [--format text|json] [--exts .py,.txt] [--check-tabs] PATH...")
            return 0
        elif a == "--format":
            i += 1; fmt = argv[i] if i < len(argv) else ""
        elif a.startswith("--format="): fmt = a.split("=", 1)[1]
        elif a == "--exts":
            i += 1; exts = argv[i] if i < len(argv) else ""
        elif a.startswith("--exts="): exts = a.split("=", 1)[1]
        elif a == "--check-tabs": check_tabs = True
        elif a.startswith("-"): print("unknown option: %s" % a, file=sys.stderr); return 2
        else: pos.append(a)
        i += 1
    if fmt not in ("text", "json") or not pos:
        print("usage: trailing_ws.py [--format text|json] [--exts .py,.txt] [--check-tabs] PATH...", file=sys.stderr); return 2
    reports = []
    for p in pos:
        if not Path(p).exists():
            print("unreadable input: %s" % p, file=sys.stderr); return 2
        reports.append(scan(p, check_tabs=check_tabs, exts=exts))
    findings, problems, files, by_kind = [], [], [], {}
    for r in reports:
        findings.extend(r["findings"]); problems.extend(r["problems"]); files.extend(r["files"])
        for k, v in r["by_kind"].items(): by_kind[k] = by_kind.get(k, 0) + v
    if problems:
        for p in problems: print("PROBLEM: %s" % p, file=sys.stderr)
        return 2
    if fmt == "json":
        print(json.dumps({"ok": True, "found": bool(findings), "count": len(findings), "findings": findings, "files": files, "by_kind": by_kind, "problems": []}, indent=2))
    else:
        for f in findings:
            print("%s:%d: trailing %s" % (f["file"], f["line"], f["kind"]))
    return 0 if not findings else 1

if __name__ == "__main__":
    sys.exit(main())
