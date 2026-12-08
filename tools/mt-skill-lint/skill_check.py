#!/usr/bin/env python3
"""Offline SKILL.md linter (stdlib only, no network).
Usage: python3 skill_check.py [--json] <dir>
Scans SKILL.md files under a directory (recursive, sorted,
skipping __pycache__). Checks: front-matter name/description
present; pinned 40-hex source commit and 64-hex SHA-256 when a
skill/plugin is referenced; no .exe/.dll/.so/.dylib references.
Exit 0 clean, 1 problems or missing dir, 2 no argument.
"""
import json
import re
import sys
from pathlib import Path

COMMIT_RE = re.compile(r"\b[0-9a-fA-F]{40}\b")
SHA_RE = re.compile(r"\b[0-9a-fA-F]{64}\b")
REF_RE = re.compile(r"\b(?:skills?|plugins?)\b", re.I)
BINARY_RE = re.compile(r"\.(exe|dll|so|dylib)\b", re.I)


def parse_front_matter(text):
    lines = text.lstrip("\ufeff").splitlines()
    if not lines or lines[0].strip() != "---":
        return None
    fields = {}
    for line in lines[1:]:
        if line.strip() == "---":
            return fields
        if ":" in line:
            key, value = line.split(":", 1)
            fields[key.strip()] = value.strip().strip("\"'")
    return None


def lint_text(text):
    if text is None:
        text = ""
    if not isinstance(text, str):
        text = str(text)
    problems = []
    fields = parse_front_matter(text)
    if fields is None:
        problems.append("front-matter: missing or unclosed --- block")
    else:
        for key in ("name", "description"):
            if not fields.get(key):
                problems.append("front-matter: missing or empty %s" % key)
    if REF_RE.search(text):
        if not COMMIT_RE.search(text):
            problems.append("pin: skill/plugin referenced without 40-hex source commit")
        if not SHA_RE.search(text):
            problems.append("pin: skill/plugin referenced without 64-hex SHA-256")
    for ext in sorted({m.group(1).lower() for m in BINARY_RE.finditer(text)}):
        problems.append("binary: .%s reference" % ext)
    return sorted(problems)


def scan_dir(root):
    root = Path(root)
    paths = sorted(p for p in root.rglob("SKILL.md")
                   if p.is_file() and "__pycache__" not in p.parts)
    files = []
    total_problems = 0
    with_problems = 0
    for path in paths:
        rel = str(path.relative_to(root))
        try:
            problems = lint_text(path.read_text(encoding="utf-8-sig"))
        except Exception as exc:
            problems = ["file: unreadable file " + type(exc).__name__]
        files.append({"file": rel, "ok": not problems, "problems": problems})
        total_problems += len(problems)
        if problems:
            with_problems += 1
    return {"files": files, "totals": {
        "files": len(files), "files_with_problems": with_problems,
        "problems": total_problems, "clean": len(files) - with_problems}}


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    json_mode = "--json" in args
    args = [a for a in args if a != "--json"]
    if not args or len(args) > 1 or any(a.startswith("-") for a in args):
        print("usage: skill_check.py [--json] <dir>", file=sys.stderr)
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
                print("%s: %s" % (entry["file"], "; ".join(entry["problems"])))
        t = result["totals"]
        print("skill_check: files=%d clean=%d files_with_problems=%d problems=%d" % (t["files"], t["clean"], t["files_with_problems"], t["problems"]))
    return 0 if result["totals"]["problems"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
