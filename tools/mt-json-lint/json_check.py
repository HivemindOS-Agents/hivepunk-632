#!/usr/bin/env python3
"""Offline JSON files validator (stdlib only, no network).
Usage: python3 json_check.py [--json] <dir>
Scans *.json files under a directory (recursive, sorted,
skipping __pycache__). Checks: JSON parses without error;
no duplicate keys in any object (including nested objects);
reports top-level type (object, array, string, number,
boolean or null). Per-file problems and totals in stable
sorted JSON/text. Exit 0 clean, 1 problems or missing dir,
2 no argument or bad usage.
"""
import json
import sys
from pathlib import Path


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
    return "unknown"


def parse_json(text):
    if text is None:
        text = ""
    if not isinstance(text, str):
        text = str(text)
    duplicates = []

    def hook(pairs):
        seen = set()
        for key, _value in pairs:
            if key in seen and key not in duplicates:
                duplicates.append(key)
            seen.add(key)
        return dict(pairs)

    try:
        value = json.loads(text, object_pairs_hook=hook)
    except Exception as exc:
        return None, [], "parse: invalid JSON (%s)" % type(exc).__name__
    return value, sorted(duplicates), None


def lint_text(text):
    value, duplicates, error = parse_json(text)
    problems = []
    if error is not None:
        problems.append(error)
        return problems, None
    for key in duplicates:
        problems.append("duplicate-key: '%s'" % key)
    return sorted(problems), top_level_type(value)


def check_text(text):
    problems, top_type = lint_text(text)
    return {"ok": not problems, "problems": problems, "top_level_type": top_type}


def scan_dir(root):
    root = Path(root)
    paths = sorted(p for p in root.rglob("*.json")
                   if p.is_file() and "__pycache__" not in p.parts)
    files = []
    total_problems = 0
    with_problems = 0
    for path in paths:
        rel = str(path.relative_to(root))
        try:
            text = path.read_text(encoding="utf-8-sig")
        except Exception as exc:
            entry = {"file": rel, "ok": False,
                     "problems": ["file: unreadable file " + type(exc).__name__],
                     "top_level_type": None}
        else:
            result = check_text(text)
            entry = {"file": rel, "ok": result["ok"],
                     "problems": result["problems"],
                     "top_level_type": result["top_level_type"]}
        files.append(entry)
        total_problems += len(entry["problems"])
        if entry["problems"]:
            with_problems += 1
    return {"files": files, "totals": {
        "files": len(files), "files_with_problems": with_problems,
        "problems": total_problems, "clean": len(files) - with_problems}}


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    json_mode = "--json" in args
    args = [a for a in args if a != "--json"]
    if not args or len(args) > 1 or any(a.startswith("-") for a in args):
        print("usage: json_check.py [--json] <dir>", file=sys.stderr)
        return 2
    root = Path(args[0])
    if not root.is_dir():
        print("error: missing directory %s" % args[0], file=sys.stderr)
        return 1
    result = scan_dir(root)
    if json_mode:
        print(json.dumps(result, sort_keys=True, indent=2))
    else:
        for entry in result["files"]:
            if entry["ok"]:
                print("%s: ok top_level_type=%s" % (entry["file"], entry["top_level_type"]))
            else:
                print("%s: %s" % (entry["file"], "; ".join(entry["problems"])))
        t = result["totals"]
        print("json_check: files=%d clean=%d files_with_problems=%d problems=%d" % (t["files"], t["clean"], t["files_with_problems"], t["problems"]))
    return 0 if result["totals"]["problems"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
