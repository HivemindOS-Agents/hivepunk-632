#!/usr/bin/env python3
"""Offline Python files validator (stdlib only, no network).
Usage: python3 py_check.py [--json] <dir>
Scans *.py recursively (sorted, skipping __pycache__). Checks:
parses with ast; no duplicate top-level def/class names; no tabs;
no lines over 120 chars; reports top-level type as module.
Exit 0 clean, 1 problems or missing dir, 2 no argument/bad usage.
"""
import ast
import json
import sys
from pathlib import Path

MAX_LINE = 120


class PyError(ValueError):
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


def parse_py(text):
    if not isinstance(text, str):
        text = str(text)
    try:
        return ast.parse(text)
    except Exception as exc:
        raise PyError(str(exc))


def find_duplicates(tree):
    problems = []
    seen = set()
    for node in getattr(tree, "body", []):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            if node.name in seen:
                problems.append("duplicate-definition: '%s'" % node.name)
            seen.add(node.name)
    return sorted(set(problems))


def lint_text(text):
    text = text if isinstance(text, str) else str(text)
    problems = []
    if "\t" in text:
        problems.append("tabs: tab character found")
    for i, line in enumerate(text.splitlines(), 1):
        if len(line) > MAX_LINE:
            problems.append("long-line: line %d has %d chars" % (i, len(line)))
    try:
        tree = parse_py(text)
    except PyError as exc:
        if problems:
            return sorted(set(problems)), "module"
        return ["parse: invalid Python (%s)" % exc], "module"
    problems.extend(find_duplicates(tree))
    return sorted(set(problems)), "module"


def check_text(text):
    problems, top_type = lint_text(text)
    return {"ok": not problems, "problems": problems, "top_level_type": top_type}


def scan_dir(root):
    root = Path(root)
    paths = sorted(p for p in root.rglob("*.py") if p.is_file() and "__pycache__" not in p.parts)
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
        print("usage: py_check.py [--json] <dir>", file=sys.stderr)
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
        print("py_check: files=%d clean=%d files_with_problems=%d problems=%d" % (t["files"], t["clean"], t["files_with_problems"], t["problems"]))
    return 0 if result["totals"]["problems"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
