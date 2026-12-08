#!/usr/bin/env python3
"""Offline JSON files validator (stdlib only, no network).
Usage: python3 json_check.py [--json] <dir>
Scans *.json recursively (sorted). Checks: parses with json;
no duplicate keys at any object level; reports top-level type.
Exit 0 clean, 1 problems or missing dir, 2 no argument/bad usage.
"""
import json
import sys
from pathlib import Path


class JsonError(ValueError):
    pass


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


def _collect(pairs, dups):
    obj = {}
    for key, val in pairs:
        if key in obj:
            dups.append(key)
        obj[key] = val
    return obj


def parse_json(text):
    if not isinstance(text, str):
        text = str(text)
    dups = []
    try:
        value = json.loads(text, object_pairs_hook=lambda pairs: _collect(pairs, dups))
    except Exception as exc:
        raise JsonError(str(exc))
    return value, sorted(set(dups))


def lint_text(text):
    try:
        value, dups = parse_json(text)
    except JsonError as exc:
        return ["parse: invalid JSON (%s)" % exc], None
    problems = ["duplicate-key: '%s'" % k for k in dups]
    return sorted(set(problems)), top_level_type(value)


def check_text(text):
    problems, top_type = lint_text(text)
    return {"ok": not problems, "problems": problems, "top_level_type": top_type}


def scan_dir(root):
    root = Path(root)
    paths = sorted(p for p in root.rglob("*.json") if p.is_file())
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
        files.append(entry)
        total += len(entry["problems"])
        if entry["problems"]:
            withp += 1
    return {"files": files, "totals": {"files": len(files), "files_with_problems": withp, "problems": total, "clean": len(files) - withp}}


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
        for e in result["files"]:
            if e["ok"]:
                print("%s: ok top_level_type=%s" % (e["file"], e["top_level_type"]))
            else:
                print("%s: %s" % (e["file"], "; ".join(e["problems"])))
        t = result["totals"]
        print("json_check: files=%d clean=%d files_with_problems=%d problems=%d" % (t["files"], t["clean"], t["files_with_problems"], t["problems"]))
    return 0 if result["totals"]["problems"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
