#!/usr/bin/env python3
"""Offline checker for pinned BankrBot/skills snapshots (stdlib only).

Reports: unclosed front matter, lowercase-only skill.md,
description over 1024 characters, missing/empty description
and missing/empty name in closed front matter. Usage:
  python3 bankr_skill_checker.py [--json] <skills-dir>
Exit 0 ok, 1 problems/missing dir, 2 no argument.
"""
import json
import sys
from pathlib import Path

PINNED_COMMIT = "8ee1465861bded02880324ae200d400e1b034936"
MAX_DESCRIPTION = 1024


def _front_matter(path):
    text = path.read_text(encoding="utf-8", errors="replace")
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None, "missing"
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            return lines[1:i], "closed"
    return None, "unclosed"


def _field(lines, key):
    for line in lines or []:
        s = line.strip()
        if s.startswith(key + ":"):
            return s.split(":", 1)[1].strip().strip('"').strip("'")
    return None


def _description(lines):
    return _field(lines, "description")


def _name(lines):
    return _field(lines, "name")


def check_skill_dir(skill_dir):
    """Return list of problem strings for one skill directory."""
    d = Path(skill_dir)
    problems = []
    upper = d / "SKILL.md"
    lower = d / "skill.md"
    if not upper.is_file():
        if lower.is_file():
            problems.append("%s: lowercase-only skill.md (expected SKILL.md)" % d)
        else:
            problems.append("%s: missing SKILL.md" % d)
        return problems
    lines, state = _front_matter(upper)
    if state == "unclosed":
        problems.append("%s/SKILL.md: unclosed front matter" % d)
    elif state == "missing":
        problems.append("%s/SKILL.md: missing front matter" % d)
    if state == "closed":
        name = _name(lines)
        if name is None:
            problems.append("%s/SKILL.md: missing name" % d)
        elif name == "":
            problems.append("%s/SKILL.md: empty name" % d)
        desc = _description(lines)
        if desc is None:
            problems.append("%s/SKILL.md: missing description" % d)
        elif desc == "":
            problems.append("%s/SKILL.md: empty description" % d)
        elif len(desc) > MAX_DESCRIPTION:
            problems.append("%s/SKILL.md: description %d chars > %d" % (d, len(desc), MAX_DESCRIPTION))
    return problems


def check(root):
    """Check every immediate subdirectory of root; return problems."""
    base = Path(root)
    if not base.is_dir():
        return ["missing directory: %s" % base]
    problems = []
    for child in sorted(p for p in base.iterdir() if p.is_dir()):
        problems.extend(check_skill_dir(child))
    # Also treat root itself as a skill if it holds SKILL.md/skill.md.
    if (base / "SKILL.md").is_file() or (base / "skill.md").is_file():
        problems.extend(check_skill_dir(base))
    return problems


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    json_mode = "--json" in args
    args = [a for a in args if a != "--json"]
    if not args:
        print("usage: bankr_skill_checker.py [--json] <skills-dir>", file=sys.stderr)
        return 2
    problems = check(args[0])
    if json_mode:
        print(json.dumps({"ok": not problems, "problems": problems}, sort_keys=True, indent=2))
    else:
        for p in problems:
            print("PROBLEM " + p)
        print("bankr_skill_checker: %d problem(s)" % len(problems))
    return 0 if not problems else 1


if __name__ == "__main__":
    raise SystemExit(main())
