#!/usr/bin/env python3
"""Offline snapshot checker (stdlib only, no network).
Usage: python3 opp_check.py [--json] <dir>
Checks aeon.yml schedules (bad cron, duplicate names) and
skills/*/SKILL.md front matter (unclosed, missing description).
Exit 0 clean, 1 problems or missing dir, 2 no argument/bad usage.
"""
import json
import re
import sys
from pathlib import Path

CRON_FIELD = re.compile(r"^[0-9*/,-]+$")


def is_cron(value):
    if value is None or not str(value).strip():
        return False
    parts = str(value).strip().strip('"').strip("'").split()
    if len(parts) != 5:
        return False
    return all(CRON_FIELD.match(p) for p in parts)


def _value(raw):
    raw = raw.strip()
    if len(raw) >= 2 and raw[0] == raw[-1] and raw[0] in "\"'":
        return raw[1:-1]
    return raw


def parse_schedules(text):
    entries = []
    in_sched = False
    current = None
    for line in text.splitlines():
        stripped = line.strip()
        if re.match(r"^schedules:\s*$", stripped):
            in_sched = True
            continue
        if in_sched and stripped and not line.startswith((" ", "\t", "-")) and ":" in stripped and not stripped.startswith("-"):
            in_sched = False
            current = None
            continue
        if not in_sched:
            continue
        m = re.match(r"^\s*-\s*(.*)$", line)
        if m:
            current = {}
            entries.append(current)
            rest = m.group(1).strip()
            if rest:
                line = rest
            else:
                continue
        if current is not None:
            m2 = re.match(r"^\s*(?:-\s*)?(name|cron)\s*:\s*(.*)$", line)
            if m2:
                current[m2.group(1)] = _value(m2.group(2))
    return entries


def check_aeon(text, rel="aeon.yml"):
    problems = []
    entries = parse_schedules(text)
    seen = {}
    for idx, entry in enumerate(entries):
        cron = entry.get("cron")
        if not is_cron(cron):
            problems.append("%s: schedule %d: bad cron '%s'" % (rel, idx, cron if cron is not None else ""))
        name = entry.get("name")
        if name:
            if name in seen:
                problems.append("%s: schedule %d: duplicate name '%s'" % (rel, idx, name))
            else:
                seen[name] = idx
    return sorted(problems)


def check_skill(text, rel="skills/demo-skill/SKILL.md"):
    problems = []
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        problems.append("%s: missing front matter" % rel)
        return sorted(problems)
    closing = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            closing = i
            break
    body = lines[1:closing] if closing is not None else lines[1:]
    fm = "\n".join(body)
    if closing is None:
        problems.append("%s: unclosed front matter" % rel)
    if not re.search(r"^name\s*:", fm, re.M):
        problems.append("%s: missing name" % rel)
    if not re.search(r"^description\s*:", fm, re.M):
        problems.append("%s: missing description" % rel)
    return sorted(problems)


def check_snapshot(root):
    root = Path(root)
    problems = []
    aeon = root / "aeon.yml"
    if aeon.is_file():
        problems.extend(check_aeon(aeon.read_text(encoding="utf-8"), "aeon.yml"))
    skills = sorted(root.rglob("SKILL.md")) if root.is_dir() else []
    for path in skills:
        if path.is_file():
            rel = str(path.relative_to(root))
            problems.extend(check_skill(path.read_text(encoding="utf-8"), rel))
    return sorted(set(problems))


def scan_dir(root):
    problems = check_snapshot(root)
    return {"ok": not problems, "problems": problems, "totals": {"problems": len(problems), "clean": 1 if not problems else 0}}


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    json_mode = "--json" in args
    args = [a for a in args if a != "--json"]
    if not args or len(args) > 1 or any(a.startswith("-") for a in args):
        print("usage: opp_check.py [--json] <dir>", file=sys.stderr)
        return 2
    root = Path(args[0])
    if not root.is_dir():
        print("error: missing directory %s" % args[0], file=sys.stderr)
        return 1
    result = scan_dir(root)
    if json_mode:
        print(json.dumps(result, sort_keys=True, indent=2))
    else:
        if result["ok"]:
            print("snapshot: ok")
        for p in result["problems"]:
            print(p)
        print("opp_check: problems=%d" % result["totals"]["problems"])
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
