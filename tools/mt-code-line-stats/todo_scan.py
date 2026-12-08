#!/usr/bin/env python3
"""Offline TODO/FIXME scanner (stdlib only, no network).
Usage: python3 todo_scan.py [--json] <dir>
Scans .py/.md/.txt/.js/.ts/.sh files (recursive, sorted, skipping
__pycache__) for tokens TODO, FIXME, XXX, HACK (case-sensitive
substring, one finding per token per line).
Exit 0 ok, 1 missing dir, 2 no argument.
"""
import json
import sys
from pathlib import Path

TOKENS = ("TODO", "FIXME", "XXX", "HACK")
EXTS = {".py", ".md", ".txt", ".js", ".ts", ".sh"}


def scan_text(text):
    findings = []
    for i, line in enumerate(text.splitlines(), 1):
        for tok in TOKENS:
            if tok in line:
                findings.append({"line": i, "token": tok})
    return findings


def scan_dir(root):
    root = Path(root)
    paths = sorted(p for p in root.rglob("*")
                   if p.is_file() and p.suffix.lower() in EXTS
                   and "__pycache__" not in p.parts)
    files = []
    findings = []
    totals = {t: 0 for t in TOKENS}
    for path in paths:
        rel = str(path.relative_to(root))
        files.append(rel)
        for f in scan_text(path.read_text(encoding="utf-8")):
            totals[f["token"]] += 1
            findings.append({"file": rel, "line": f["line"], "token": f["token"]})
    findings.sort(key=lambda x: (x["file"], x["line"], x["token"]))
    return {"files": files, "findings": findings, "totals": totals}


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    json_mode = "--json" in args
    args = [a for a in args if a != "--json"]
    if not args:
        print("usage: todo_scan.py [--json] <dir>", file=sys.stderr)
        return 2
    root = Path(args[0])
    if not root.is_dir():
        print("error: missing directory %s" % args[0], file=sys.stderr)
        return 1
    result = scan_dir(root)
    if json_mode:
        print(json.dumps(result, sort_keys=True, indent=2))
    else:
        for f in result["findings"]:
            print("%s:%d: %s" % (f["file"], f["line"], f["token"]))
        t = result["totals"]
        print("todo_scan: files=%d findings=%d TODO=%d FIXME=%d XXX=%d HACK=%d"
              % (len(result["files"]), len(result["findings"]), t["TODO"], t["FIXME"], t["XXX"], t["HACK"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
