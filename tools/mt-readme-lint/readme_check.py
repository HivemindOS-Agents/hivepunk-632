#!/usr/bin/env python3
"""Offline README.md linter (stdlib only, no network).
Usage: python3 readme_check.py [--json] <dir>
Scans README.md files under a directory (recursive, sorted,
skipping __pycache__). Checks: a top-level title (first
non-empty line is a level-1 heading); a Usage/How-to section
with non-empty body; an UNTESTED or limitations note anywhere;
no empty sections. Per-file problems and totals in stable
sorted JSON/text. Exit 0 clean, 1 problems or missing dir,
2 no argument or bad usage.
"""
import json
import re
import sys
from pathlib import Path

HEADING_RE = re.compile(r"^(#{1,6})\s+(.*\S)\s*$")


def _headings(lines):
    out = []
    for i, line in enumerate(lines):
        m = HEADING_RE.match(line)
        if m:
            out.append({"index": i, "level": len(m.group(1)), "title": m.group(2).strip()})
    return out


def _body(lines, heading, headings):
    end = len(lines)
    for other in headings:
        if other["index"] > heading["index"] and other["level"] <= heading["level"]:
            end = other["index"]
            break
    body = []
    for line in lines[heading["index"] + 1:end]:
        if HEADING_RE.match(line):
            continue
        body.append(line)
    return body


def parse_readme(text):
    if text is None:
        text = ""
    if not isinstance(text, str):
        text = str(text)
    text = text.lstrip("\ufeff")
    lines = text.splitlines()
    headings = _headings(lines)
    sections = []
    for h in headings:
        sections.append({"title": h["title"], "level": h["level"], "body": _body(lines, h, headings)})
    return {"lines": lines, "headings": headings, "sections": sections}


def _is_usage(title):
    t = title.lower().replace("-", " ")
    return "usage" in t or "how to" in t or "howto" in t


def lint_text(text):
    if text is None:
        text = ""
    if not isinstance(text, str):
        text = str(text)
    text = text.lstrip("\ufeff")
    parsed = parse_readme(text)
    problems = []
    first = next((ln for ln in parsed["lines"] if ln.strip()), None)
    m = HEADING_RE.match(first) if first is not None else None
    if not m or len(m.group(1)) != 1:
        problems.append("title: missing top-level title")
    usage_sections = [s for s in parsed["sections"] if _is_usage(s["title"])]
    if not usage_sections:
        problems.append("usage: missing Usage/How-to section")
    elif not any(ln.strip() for s in usage_sections for ln in s["body"]):
        problems.append("usage: Usage/How-to section empty")
    lowered = text.lower()
    if "untested" not in lowered and "limitation" not in lowered:
        problems.append("untested: missing UNTESTED or limitations note")
    for pos, section in enumerate(parsed["sections"]):
        if pos == 0:
            continue
        if not any(ln.strip() for ln in section["body"]):
            problems.append("empty-section: '%s' section empty" % section["title"])
    return sorted(problems)


def scan_dir(root):
    root = Path(root)
    paths = sorted(p for p in root.rglob("README.md")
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
        print("usage: readme_check.py [--json] <dir>", file=sys.stderr)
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
        print("readme_check: files=%d clean=%d files_with_problems=%d problems=%d" % (t["files"], t["clean"], t["files_with_problems"], t["problems"]))
    return 0 if result["totals"]["problems"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
