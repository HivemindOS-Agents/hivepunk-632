#!/usr/bin/env python3
"""Offline GOAL.md linter (stdlib only, no network).
Usage: python3 goal_check.py [--json] <dir>
Scans GOAL.md files under a directory (recursive, sorted,
skipping __pycache__). Checks: a checkable Goal section
(non-empty, at least 10 chars); a Why section with an http(s)
link; Done criteria with at least one bullet; a Tasks section
with 3-5 bullets and exactly one marked [in progress].
Exit 0 clean, 1 problems or missing dir, 2 no argument.
"""
import json
import re
import sys
from pathlib import Path

HEADING_RE = re.compile(r"^(#{1,6})\s+(.*\S)\s*$")
BULLET_RE = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+(.*\S)\s*$")
URL_RE = re.compile(r"https?://[^\s)\]>\"'<>]+")


def _canonical(title):
    t = title.strip().lower()
    if "goal" in t:
        return "goal"
    if "why" in t or "rationale" in t:
        return "why"
    if "done" in t:
        return "done"
    if "task" in t:
        return "tasks"
    return None


def parse_goal(text):
    if text is None:
        text = ""
    if not isinstance(text, str):
        text = str(text)
    text = text.lstrip("\ufeff")
    sections = {}
    current = None
    for line in text.splitlines():
        m = HEADING_RE.match(line)
        if m:
            current = _canonical(m.group(2))
            if current is not None and current not in sections:
                sections[current] = []
            continue
        if current is not None:
            sections[current].append(line)
    return sections


def _nonempty(lines):
    return [ln.strip() for ln in lines if ln.strip()]


def _bullets(lines):
    out = []
    for ln in lines:
        m = BULLET_RE.match(ln)
        if m:
            out.append(m.group(1).strip())
    return out


def lint_text(text):
    sections = parse_goal(text)
    problems = []
    if "goal" not in sections:
        problems.append("goal: missing Goal section")
    else:
        body = " ".join(_nonempty(sections["goal"]))
        if len(body) < 10:
            problems.append("goal: Goal section missing or too short (checkable goal)")
    if "why" not in sections:
        problems.append("why: missing Why section")
    else:
        body = "\n".join(sections["why"])
        if not _nonempty(sections["why"]):
            problems.append("why: Why section empty")
        if not URL_RE.search(body):
            problems.append("why: Why section missing http(s) link")
    if "done" not in sections:
        problems.append("done: missing Done section")
    else:
        if not _bullets(sections["done"]):
            problems.append("done: Done section needs at least one bullet criterion")
    if "tasks" not in sections:
        problems.append("tasks: missing Tasks section")
    else:
        bullets = _bullets(sections["tasks"])
        if not (3 <= len(bullets) <= 5):
            problems.append("tasks: expected 3-5 task bullets, found %d" % len(bullets))
        in_progress = [b for b in bullets if "[in progress]" in b.lower()]
        if len(in_progress) != 1:
            problems.append("tasks: expected exactly one [in progress] task, found %d" % len(in_progress))
    return sorted(problems)


def scan_dir(root):
    root = Path(root)
    paths = sorted(p for p in root.rglob("GOAL.md")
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
        print("usage: goal_check.py [--json] <dir>", file=sys.stderr)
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
        print("goal_check: files=%d clean=%d files_with_problems=%d problems=%d" % (t["files"], t["clean"], t["files_with_problems"], t["problems"]))
    return 0 if result["totals"]["problems"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
