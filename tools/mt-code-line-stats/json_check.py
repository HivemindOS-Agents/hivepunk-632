#!/usr/bin/env python3
"""Offline JSON validator (stdlib only, no network).
Usage: python3 json_check.py [--json] <dir>
Scans .json files under a directory (recursive, sorted, skipping
__pycache__), parses each with the stdlib json parser, reports
per-file ok/error with line and column. Empty input is an error.
Exit 0 all valid, 1 any invalid or missing dir, 2 no argument.
"""
import json
import sys
from pathlib import Path


def validate_text(text):
    if not text.strip():
        return {"ok": False, "error": "empty input"}
    try:
        json.loads(text)
    except json.JSONDecodeError as exc:
        return {"ok": False, "error": "JSONDecodeError: %s at line %d column %d" % (exc.msg, exc.lineno, exc.colno)}
    return {"ok": True, "error": ""}


def scan_dir(root):
    root = Path(root)
    paths = sorted(p for p in root.rglob("*.json")
                   if p.is_file() and "__pycache__" not in p.parts)
    files = []
    valid = 0
    invalid = 0
    for path in paths:
        rel = str(path.relative_to(root))
        try:
            result = validate_text(path.read_text(encoding="utf-8"))
        except Exception as exc:
            result = {"ok": False, "error": type(exc).__name__ + ": " + str(exc)}
        entry = {"file": rel}
        entry.update(result)
        files.append(entry)
        if result["ok"]:
            valid += 1
        else:
            invalid += 1
    return {"files": files, "totals": {"files": len(files), "valid": valid, "invalid": invalid}}


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    json_mode = "--json" in args
    args = [a for a in args if a != "--json"]
    if not args:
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
                print("%s: ok" % entry["file"])
            else:
                print("%s: invalid: %s" % (entry["file"], entry["error"]))
        t = result["totals"]
        print("json_check: files=%d valid=%d invalid=%d" % (t["files"], t["valid"], t["invalid"]))
    return 0 if result["totals"]["invalid"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
