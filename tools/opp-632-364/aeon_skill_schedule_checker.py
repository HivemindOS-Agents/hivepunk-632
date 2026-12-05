#!/usr/bin/env python3
"""Offline checker for skills + aeon.yml schedules (stdlib only).

Pinned snapshot: aeonfun/aeon 43516abfa6ed578c3ff40f740b7279f3a0bd7823
Usage: python3 aeon_skill_schedule_checker.py [--json] <snapshot-dir>
Exit 0 no problems, 1 problems/missing dir, 2 no argument. No network.
"""
import json
import re
import sys
from pathlib import Path

PINNED_COMMIT = "43516abfa6ed578c3ff40f740b7279f3a0bd7823"
MAX_DESC = 1024
CRON_FIELD = re.compile(r"^[0-9*,/\-]+$")


def _field(lines, key):
    for line in lines:
        s = line.strip()
        if s.startswith(key + ":"):
            v = s.split(":", 1)[1].strip().strip('"').strip("'")
            return v
    return None


def check_skill_text(text, label):
    problems = []
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return [label + ": missing front matter"], None
    close = next((i for i in range(1, len(lines)) if lines[i].strip() == "---"), None)
    if close is None:
        # Unclosed front matter: still register a parsed name so
        # schedules referencing it are not also reported unknown.
        return [label + ": unclosed front matter"], _field(lines[1:], "name")
    fm = lines[1:close]
    name = _field(fm, "name")
    if name is None:
        problems.append(label + ": missing name")
    elif name == "":
        problems.append(label + ": empty name")
    desc = _field(fm, "description")
    if desc is None:
        problems.append(label + ": missing description")
    elif desc == "":
        problems.append(label + ": empty description")
    elif len(desc) > MAX_DESC:
        problems.append(label + ": description %d chars > %d" % (len(desc), MAX_DESC))
    return problems, name


def parse_aeon_yml(text):
    """Parse documented schedules subset. Returns (entries, errors).
    Entry: {name, skill, cron, events(list or None)}."""
    entries, errors = [], []
    lines = text.splitlines()
    if not any(l.strip() == "schedules:" for l in lines):
        return [], ["aeon.yml: missing schedules"]
    cur = None
    in_reactive = False
    def flush():
        if cur is not None:
            entries.append(cur)
    for raw in lines:
        if raw.strip() == "schedules:":
            continue
        stripped = raw.strip()
        if stripped.startswith("- ") and raw[:1] in (" ", "\t"):
            flush()
            cur = {"name": None, "skill": None, "cron": None, "events": None}
            in_reactive = False
            rest = stripped[2:].strip()
            if rest:
                k, _, v = rest.partition(":")
                cur[k.strip()] = v.strip().strip('"').strip("'")
            continue
        if cur is None or not stripped or stripped.startswith("#"):
            continue
        if stripped == "reactive:":
            in_reactive = True
            continue
        if ":" not in stripped:
            errors.append("aeon.yml: unparsable line %r" % stripped)
            continue
        k, _, v = stripped.partition(":")
        k, v = k.strip(), v.strip()
        if in_reactive and k == "events":
            ev = v.strip("[]")
            cur["events"] = [e.strip().strip('"').strip("'") for e in ev.split(",") if e.strip()]
            in_reactive = False
        elif k in ("name", "skill", "cron"):
            cur[k] = v.strip('"').strip("'")
    flush()
    if not entries:
        errors.append("aeon.yml: empty schedules")
    return entries, errors


def check_aeon_yml(text, known_skills):
    entries, problems = parse_aeon_yml(text)
    seen = set()
    for i, e in enumerate(entries):
        label = "aeon.yml schedule %d" % i
        if not e.get("name"):
            problems.append(label + ": missing name")
        elif e["name"] in seen:
            problems.append(label + ": duplicate name %s" % e["name"])
        else:
            seen.add(e["name"])
        if not e.get("skill"):
            problems.append(label + ": missing skill")
        elif known_skills is not None and e["skill"] not in known_skills:
            problems.append(label + ": unknown skill %s" % e["skill"])
        cron = e.get("cron")
        events = e.get("events")
        if cron:
            fields = cron.split()
            if len(fields) != 5 or not all(CRON_FIELD.match(f) for f in fields):
                problems.append(label + ": bad cron %r" % cron)
        elif events:
            if not events:
                problems.append(label + ": empty reactive events")
        else:
            problems.append(label + ": missing cron and reactive events")
    return problems


def find_skills(root):
    root = Path(root)
    found = []
    for p in sorted(root.rglob("SKILL.md")):
        found.append(p)
    return found


def check_snapshot(root):
    root = Path(root)
    problems = []
    known = set()
    for p in find_skills(root):
        label = str(p.relative_to(root))
        probs, name = check_skill_text(p.read_text(encoding="utf-8"), label)
        problems.extend(probs)
        if name:
            known.add(name)
    yml = root / "aeon.yml"
    if not yml.is_file():
        problems.append("aeon.yml: missing")
    else:
        problems.extend(check_aeon_yml(yml.read_text(encoding="utf-8"), known))
    return sorted(problems)


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    json_mode = "--json" in args
    args = [a for a in args if a != "--json"]
    if not args:
        print("usage: aeon_skill_schedule_checker.py [--json] <snapshot-dir>", file=sys.stderr)
        return 2
    root = Path(args[0])
    if not root.is_dir():
        print("error: missing directory %s" % args[0], file=sys.stderr)
        return 1
    problems = check_snapshot(root)
    if json_mode:
        print(json.dumps({"ok": not problems, "problems": problems}, sort_keys=True, indent=2))
    else:
        for p in problems:
            print("PROBLEM " + p)
        print("aeon_skill_schedule_checker: %d problem(s)" % len(problems))
    return 0 if not problems else 1


if __name__ == "__main__":
    raise SystemExit(main())
