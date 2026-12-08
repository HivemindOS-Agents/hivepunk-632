#!/usr/bin/env python3
"""Offline Python line checker (stdlib only, no network).
Usage: python3 line_check.py [--json] [--summary] [--only-errors] <dir>
Scans *.py recursively (sorted).
Checks: non-empty; trailing whitespace; line length >100; TODO/FIXME;
tab indentation; missing final newline.
Opt-in --summary: final totals line in text mode, summary field in --json.
Opt-in --only-errors: suppress/filter clean files, totals unchanged.
Default output unchanged when flags absent.
Exit 0 clean, 1 problems or missing dir, 2 no argument/bad usage.
"""
import json
import sys
from pathlib import Path

MAX_LEN = 100


def check_text(text, suffix=".py"):
    problems = []
    if not text.strip():
        return {"ok": False, "problems": ["empty: file has no content"]}
    if not text.endswith("\n"):
        problems.append("no-final-newline: file does not end with newline")
    for n, line in enumerate(text.splitlines(), 1):
        if line != line.rstrip(" \t"):
            problems.append("trailing-whitespace: line %d" % n)
        if len(line) > MAX_LEN:
            problems.append("long-line: line %d length %d" % (n, len(line)))
        if "TODO" in line or "FIXME" in line:
            problems.append("todo-marker: line %d" % n)
        if line.startswith("\t"):
            problems.append("tab-indent: line %d" % n)
    return {"ok": not problems, "problems": sorted(problems)}


check = check_text


def summary_string(totals):
    return "files=%d clean=%d files_with_problems=%d problems=%d" % (totals["files"], totals["clean"], totals["files_with_problems"], totals["problems"])


def scan_dir(root, summary=False, only_errors=False):
    root = Path(root)
    paths = sorted(p for p in root.rglob("*") if p.is_file() and p.suffix == ".py")
    files = []
    total = withp = 0
    for path in paths:
        rel = str(path.relative_to(root))
        try:
            text = path.read_text(encoding="utf-8")
        except Exception as exc:
            entry = {"file": rel, "ok": False, "problems": ["file: unreadable file " + type(exc).__name__]}
        else:
            r = check_text(text, path.suffix)
            entry = {"file": rel, "ok": r["ok"], "problems": r["problems"]}
        total += len(entry["problems"])
        if entry["problems"]:
            withp += 1
        files.append(entry)
    totals = {"files": len(paths), "files_with_problems": withp, "problems": total, "clean": len(paths) - withp}
    if only_errors:
        files = [e for e in files if not e["ok"]]
    result = {"files": files, "totals": totals}
    if summary:
        result["summary"] = summary_string(totals)
    return result


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    json_mode = "--json" in args
    summary = "--summary" in args
    only_errors = "--only-errors" in args
    args = [a for a in args if a not in ("--json", "--summary", "--only-errors")]
    if not args or len(args) > 1 or any(a.startswith("-") for a in args):
        print("usage: line_check.py [--json] [--summary] [--only-errors] <dir>", file=sys.stderr)
        return 2
    root = Path(args[0])
    if not root.is_dir():
        print("error: missing directory %s" % args[0], file=sys.stderr)
        return 1
    result = scan_dir(root, summary=summary, only_errors=only_errors)
    if json_mode:
        print(json.dumps(result, sort_keys=True, indent=2))
    else:
        for e in result["files"]:
            if only_errors and e["ok"]:
                continue
            if e["ok"]:
                print("%s: ok" % e["file"])
            else:
                print("%s: %s" % (e["file"], "; ".join(e["problems"])))
        t = result["totals"]
        print("line_check: " + summary_string(t))
        if summary:
            print("summary: " + summary_string(t))
    return 0 if result["totals"]["problems"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
