#!/usr/bin/env python3
"""Offline JSON files validator (stdlib only, no network).
Usage: python3 json_check.py [--json] [--explain] [--only-errors] [--summary] <dir>
Scans *.json recursively (sorted).
Checks: parses as JSON; no duplicate keys in any object; reports top-level type.
--explain (opt-in): one-line explanation per reported problem; default output unchanged.
--only-errors (opt-in): suppress clean-file lines in text mode and filter clean files in --json mode; default output unchanged.
--summary (opt-in): final totals line in text mode and summary field in --json; default output unchanged.
Exit 0 clean, 1 problems or missing dir, 2 no argument/bad usage.
"""
import json
import sys
from pathlib import Path

EXT = ".json"


def top_level_type(value):
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "boolean"
    if isinstance(value, dict):
        return "object"
    if isinstance(value, list):
        return "array"
    if isinstance(value, str):
        return "string"
    if isinstance(value, (int, float)):
        return "number"
    return "null"


def explain_problem(problem):
    """Return one plain line explaining a single reported problem."""
    if problem.startswith("duplicate-key:"):
        key = problem.split(":", 1)[1].strip()
        return "duplicate-key: key %s appears more than once in the same object, so a reader may silently keep only the last value." % key
    if problem.startswith("parse:"):
        return "parse: the file is not valid JSON, so it cannot be loaded as data."
    if problem.startswith("file:"):
        return "file: the file could not be read, so its contents could not be checked."
    return "problem: " + problem


def format_summary(totals):
    return "files=%d clean=%d files_with_problems=%d problems=%d" % (totals["files"], totals["clean"], totals["files_with_problems"], totals["problems"])


def _parse(text):
    dups = []
    def hook(pairs):
        obj = {}
        for k, v in pairs:
            if k in obj and k not in dups:
                dups.append(k)
            obj[k] = v
        return obj
    value = json.loads(text, object_pairs_hook=hook)
    return value, sorted(set(dups))


def check_text(text):
    try:
        value, dups = _parse(text)
    except Exception as exc:
        return {"ok": False, "problems": ["parse: invalid JSON (%s)" % type(exc).__name__], "top_level_type": None}
    problems = sorted("duplicate-key: '%s'" % k for k in dups)
    return {"ok": not problems, "problems": problems, "top_level_type": top_level_type(value)}


check = check_text


def scan_dir(root, explain=False, only_errors=False, summary=False):
    root = Path(root)
    paths = sorted(p for p in root.rglob("*") if p.is_file() and p.suffix == EXT)
    files = []
    total = withp = 0
    for path in paths:
        rel = str(path.relative_to(root))
        try:
            text = path.read_text(encoding="utf-8")
        except Exception as exc:
            entry = {"file": rel, "ok": False, "problems": ["file: unreadable file " + type(exc).__name__], "top_level_type": None}
        else:
            r = check_text(text)
            entry = {"file": rel, "ok": r["ok"], "problems": r["problems"], "top_level_type": r["top_level_type"]}
        if explain:
            entry["explanations"] = [explain_problem(p) for p in entry["problems"]]
        total += len(entry["problems"])
        if entry["problems"]:
            withp += 1
        if only_errors and not entry["problems"]:
            continue
        files.append(entry)
    totals = {"files": len(paths), "files_with_problems": withp, "problems": total, "clean": len(paths) - withp}
    result = {"files": files, "totals": totals}
    if summary:
        result["summary"] = format_summary(totals)
    return result


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    json_mode = "--json" in args
    explain = "--explain" in args
    only_errors = "--only-errors" in args
    summary = "--summary" in args
    args = [a for a in args if a not in ("--json", "--explain", "--only-errors", "--summary")]
    if not args or len(args) > 1 or any(a.startswith("-") for a in args):
        print("usage: json_check.py [--json] [--explain] [--only-errors] [--summary] <dir>", file=sys.stderr)
        return 2
    root = Path(args[0])
    if not root.is_dir():
        print("error: missing directory %s" % args[0], file=sys.stderr)
        return 1
    result = scan_dir(root, explain=explain, only_errors=only_errors, summary=summary)
    if json_mode:
        print(json.dumps(result, sort_keys=True, indent=2))
    else:
        for e in result["files"]:
            if e["ok"]:
                print("%s: ok top_level_type=%s" % (e["file"], e["top_level_type"]))
            else:
                print("%s: %s" % (e["file"], "; ".join(e["problems"])))
                if explain:
                    for exp in e.get("explanations", []):
                        print("explain: " + exp)
        t = result["totals"]
        print("json_check: files=%d clean=%d files_with_problems=%d problems=%d" % (t["files"], t["clean"], t["files_with_problems"], t["problems"]))
        if summary:
            print("summary: " + result["summary"])
    return 0 if result["totals"]["problems"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
