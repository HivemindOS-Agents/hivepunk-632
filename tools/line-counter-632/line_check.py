#!/usr/bin/env python3
"""Offline Python line checker (stdlib only, no network).
Usage: python3 line_check.py [--json] [--summary] [--only-errors] [--explain] [--count-only] <dir>
Scans *.py recursively (sorted).
Checks: non-empty; trailing whitespace; line length >100; TODO/FIXME;
tab indentation; missing final newline.
Opt-in --summary: final totals line in text mode, summary field in --json.
Opt-in --only-errors: suppress/filter clean files, totals unchanged.
Opt-in --explain: explain line per problem in text, explain field in --json.
Opt-in --count-only: only `path: lines=X problems=Y` in text, same counts in --json.
Default output unchanged when flags absent.
Exit 0 clean, 1 problems or missing dir, 2 no argument/bad usage.
"""
import json
import sys
from pathlib import Path

MAX_LEN = 100
FLAGS = ("--json", "--summary", "--only-errors", "--explain", "--count-only")


def check_text(text, suffix=".py"):
    problems = []
    if not text.strip():
        return {"ok": False, "problems": ["empty: file has no content"], "lines": len(text.splitlines())}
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
    return {"ok": not problems, "problems": sorted(problems), "lines": len(text.splitlines())}


check = check_text


def explain_problem(problem):
    if problem.startswith("empty:"):
        return "empty: an empty file carries no code for a reader to run or review."
    if problem.startswith("trailing-whitespace:"):
        return "trailing-whitespace: invisible trailing spaces/tabs add diff noise and can hide real changes."
    if problem.startswith("long-line:"):
        return "long-line: an overlong line is hard to read and review on one screen."
    if problem.startswith("todo-marker:"):
        return "todo-marker: a TODO/FIXME marker signals unfinished work left in the source."
    if problem.startswith("tab-indent:"):
        return "tab-indent: tab indentation mixes with spaces and can break consistent indentation."
    if problem.startswith("no-final-newline:"):
        return "no-final-newline: a missing final newline makes diffs and tools treat the file oddly."
    if problem.startswith("file:"):
        return "file: the file could not be read, so its contents could not be checked."
    return "problem: " + problem


def summary_string(totals):
    return "files=%d clean=%d files_with_problems=%d problems=%d" % (totals["files"], totals["clean"], totals["files_with_problems"], totals["problems"])


def scan_dir(root, summary=False, only_errors=False, explain=False, count_only=False):
    root = Path(root)
    paths = sorted(p for p in root.rglob("*") if p.is_file() and p.suffix == ".py")
    files = []
    total = withp = 0
    for path in paths:
        rel = str(path.relative_to(root))
        try:
            text = path.read_text(encoding="utf-8")
        except Exception as exc:
            problems = ["file: unreadable file " + type(exc).__name__]
            entry = {"file": rel, "ok": False, "problems": problems, "lines": 0}
        else:
            r = check_text(text, path.suffix)
            entry = {"file": rel, "ok": r["ok"], "problems": r["problems"], "lines": r["lines"]}
        expl = [explain_problem(p) for p in entry["problems"]] if explain else None
        total += len(entry["problems"])
        if entry["problems"]:
            withp += 1
        if count_only:
            counted = {"file": rel, "lines": entry["lines"], "problems": len(entry["problems"])}
            if explain:
                counted["explain"] = expl
            counted["_ok"] = entry["ok"]
            counted["_problems_list"] = entry["problems"]
            files.append(counted)
        else:
            out = {"file": rel, "ok": entry["ok"], "problems": entry["problems"]}
            if explain:
                out["explain"] = expl
            files.append(out)
    totals = {"files": len(paths), "files_with_problems": withp, "problems": total, "clean": len(paths) - withp}
    if only_errors:
        if count_only:
            files = [e for e in files if not e["_ok"]]
        else:
            files = [e for e in files if not e["ok"]]
    result = {"files": files, "totals": totals}
    if summary:
        result["summary"] = summary_string(totals)
    return result


def _public(entry, count_only):
    if not count_only:
        return entry
    return {k: v for k, v in entry.items() if not k.startswith("_")}


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    json_mode = "--json" in args
    summary = "--summary" in args
    only_errors = "--only-errors" in args
    explain = "--explain" in args
    count_only = "--count-only" in args
    args = [a for a in args if a not in FLAGS]
    if not args or len(args) > 1 or any(a.startswith("-") for a in args):
        print("usage: line_check.py [--json] [--summary] [--only-errors] [--explain] [--count-only] <dir>", file=sys.stderr)
        return 2
    root = Path(args[0])
    if not root.is_dir():
        print("error: missing directory %s" % args[0], file=sys.stderr)
        return 1
    result = scan_dir(root, summary=summary, only_errors=only_errors, explain=explain, count_only=count_only)
    if json_mode:
        public = {"files": [_public(e, count_only) for e in result["files"]], "totals": result["totals"]}
        if summary:
            public["summary"] = result["summary"]
        print(json.dumps(public, sort_keys=True, indent=2))
    elif count_only:
        for e in result["files"]:
            print("%s: lines=%d problems=%d" % (e["file"], e["lines"], e["problems"]))
            if explain:
                for exp in e.get("explain", []):
                    print("explain: " + exp)
        if summary:
            print("summary: " + summary_string(result["totals"]))
    else:
        for e in result["files"]:
            if e["ok"]:
                print("%s: ok" % e["file"])
            else:
                print("%s: %s" % (e["file"], "; ".join(e["problems"])))
                if explain:
                    for exp in e.get("explain", []):
                        print("explain: " + exp)
        t = result["totals"]
        print("line_check: " + summary_string(t))
        if summary:
            print("summary: " + summary_string(t))
    return 0 if result["totals"]["problems"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
