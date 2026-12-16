#!/usr/bin/env python3
"""Validate text-file endings and whitespace, offline. Stdlib-only.

Checks per file: NUL bytes, mixed line endings (CRLF/LF/CR),
non-Unix endings when --unix is given, missing final newline,
trailing whitespace on a line, trailing blank lines at end of
file. Inputs are data only. Exit: 0 clean, 1 findings, 2 usage.
"""
import json, sys
from pathlib import Path
__all__ = ["check_text", "check_bytes", "check_file", "main"]

def check_text(text, unix=False):
    problems = []
    if "\x00" in text:
        problems.append("contains NUL byte")
    crlf = text.count("\r\n")
    lf_only = text.count("\n") - crlf
    cr_only = text.count("\r") - crlf
    kinds = [n for n, c in (("CRLF", crlf), ("LF", lf_only), ("CR", cr_only)) if c]
    if len(kinds) > 1:
        problems.append("mixed line endings: " + ", ".join(kinds))
    if unix and (crlf or cr_only):
        problems.append("non-Unix line ending (CRLF/CR) found")
    if text and not text.endswith(("\n", "\r")):
        problems.append("missing final newline")
    lines = text.splitlines()
    for lineno, line in enumerate(lines, 1):
        if line != line.rstrip(" \t"):
            problems.append("line %d: trailing whitespace" % lineno)
    trailing = 0
    for line in reversed(lines):
        if line == "":
            trailing += 1
        else:
            break
    if trailing:
        problems.append("%d trailing blank line(s) at end of file" % trailing)
    return {"ok": not problems, "problems": problems, "lines": len(lines),
            "crlf": crlf, "lf": lf_only, "cr": cr_only}

def check_bytes(data, unix=False):
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError as exc:
        return {"ok": False, "problems": ["not valid UTF-8: %s" % exc], "lines": 0, "crlf": 0, "lf": 0, "cr": 0}
    return check_text(text, unix=unix)

def check_file(path, unix=False):
    rep = check_bytes(Path(path).read_bytes(), unix=unix)
    rep["file"] = str(path)
    return rep

def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    fmt, unix, pos = "text", False, []
    i = 0
    while i < len(argv):
        a = argv[i]
        if a in ("-h", "--help"):
            print("usage: line_check.py [--format text|json] [--unix] FILE..."); return 0
        elif a == "--unix": unix = True
        elif a == "--format":
            i += 1; fmt = argv[i] if i < len(argv) else ""
        elif a.startswith("--format="): fmt = a.split("=", 1)[1]
        elif a.startswith("-"): print("unknown option: %s" % a, file=sys.stderr); return 2
        else: pos.append(a)
        i += 1
    if fmt not in ("text", "json") or not pos:
        print("usage: line_check.py [--format text|json] [--unix] FILE...", file=sys.stderr); return 2
    reports = []
    for p in pos:
        if not Path(p).is_file():
            print("unreadable input: %s" % p, file=sys.stderr); return 2
        reports.append(check_file(p, unix=unix))
    ok = all(r["ok"] for r in reports)
    if fmt == "json":
        print(json.dumps({"ok": ok, "files": reports}, indent=2))
    else:
        for r in reports:
            if r["ok"]:
                print("ok %s (%d lines)" % (r["file"], r["lines"]))
            else:
                for p in r["problems"]: print("PROBLEM %s: %s" % (r["file"], p), file=sys.stderr)
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main())
