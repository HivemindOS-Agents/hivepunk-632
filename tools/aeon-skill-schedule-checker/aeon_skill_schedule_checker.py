#!/usr/bin/env python3
"""Offline Aeon skill & schedule checker (stdlib only, no network).

Validates aeon.yml schedules in a checkout or synthetic fixture
against skill files found in any of three layouts, via
flat_layout_loader.find_skill:

    skills/<name>/SKILL.md    nested
    <name>/SKILL.md           one-folder
    skill-<name>.md           flat

The documented reactive schedule (events without cron) is
allowed; its absent cron is labelled UNKNOWN, never a problem.
A non-reactive schedule without cron is a problem, and a schedule
referencing a skill found in no layout is a problem.

UNTESTED: never run as of the step that wrote this file. The
host self-test output in the inputs covers a previous version.
Publishes, posts and uploads nothing; reads only local files.

Usage:

    python3 aeon_skill_schedule_checker.py <checkout-or-fixture>

Exit 0 if every schedule validates, 1 if any problem, 2 on
usage error. Prints one line per schedule: name, skill, layout,
cron label (FACT if present, UNKNOWN if reactive and absent),
and OK / PROBLEM.
"""
import re
import sys
from pathlib import Path

try:
    from flat_layout_loader import find_skill as _loader_find_skill
except Exception:  # pragma: no cover - fallback if loader absent
    _loader_find_skill = None

SKILL_FILE = "SKILL.md"
NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9.\-]*$")


def _fallback_find_skill(root, name):
    root = Path(root)
    if not NAME_RE.match(name or ""):
        return None
    for path in (root / "skills" / name / SKILL_FILE,
                 root / name / SKILL_FILE,
                 root / ("skill-" + name + ".md")):
        if path.is_file():
            return path
    return None


def find_skill(root, name):
    """Resolve name in nested, one-folder or flat layout."""
    if _loader_find_skill is not None:
        found = _loader_find_skill(root, name)
        if found is not None:
            return found
    return _fallback_find_skill(root, name)


def layout_of(path, root):
    """'nested', 'one-folder', 'flat' or 'unknown' for path."""
    try:
        parts = Path(path).resolve().relative_to(Path(root).resolve()).parts
    except ValueError:
        return "unknown"
    if len(parts) == 3 and parts[0] == "skills" and parts[2] == SKILL_FILE:
        return "nested"
    if len(parts) == 2 and parts[1] == SKILL_FILE:
        return "one-folder"
    if len(parts) == 1 and parts[0].startswith("skill-") and parts[0].endswith(".md"):
        return "flat"
    return "unknown"


def parse_schedules(text):
    """Parse the documented schedules subset of aeon.yml.

    Returns a list of dicts with keys name, skill, cron (str or
    None), reactive (bool), events (list). Line-based subset
    parser only; it does not claim to parse arbitrary YAML.
    """
    schedules = []
    current = None
    in_events = False
    for raw in text.splitlines():
        line = raw.rstrip()
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if stripped.startswith("- name:"):
            if current is not None:
                schedules.append(current)
            name = stripped.split(":", 1)[1].strip().strip('"').strip("'")
            current = {"name": name, "skill": None, "cron": None,
                       "reactive": False, "events": []}
            in_events = False
            continue
        if current is None:
            continue
        if stripped.startswith("skill:"):
            current["skill"] = stripped.split(":", 1)[1].strip().strip('"').strip("'")
            in_events = False
        elif stripped.startswith("cron:"):
            current["cron"] = stripped.split(":", 1)[1].strip().strip('"').strip("'")
            in_events = False
        elif stripped.startswith("reactive:"):
            current["reactive"] = True
            in_events = False
        elif stripped.startswith("events:"):
            current["reactive"] = True
            rest = stripped.split(":", 1)[1].strip()
            if rest.startswith("[") and rest.endswith("]"):
                inner = rest[1:-1].strip()
                current["events"] = [e.strip().strip('"').strip("'")
                                      for e in inner.split(",") if e.strip()]
            in_events = True
        elif in_events and stripped.startswith("- "):
            current["events"].append(stripped[2:].strip().strip('"').strip("'"))
    if current is not None:
        schedules.append(current)
    return schedules


def check_schedule(root, schedule):
    """Validate one schedule dict; return a result dict."""
    problems = []
    name = schedule.get("name") or ""
    skill = schedule.get("skill") or ""
    cron = schedule.get("cron")
    reactive = bool(schedule.get("reactive"))
    events = schedule.get("events") or []
    if not name:
        problems.append("schedule has no name")
    if not skill:
        problems.append("schedule %s has no skill" % (name or "?"))
    if reactive:
        if not events:
            problems.append("reactive schedule %s has no events" % name)
        cron_label = "FACT" if cron else "UNKNOWN"
    else:
        if not cron:
            problems.append("schedule %s has neither cron nor reactive" % name)
        cron_label = "FACT" if cron else "UNKNOWN"
    path = find_skill(root, skill) if skill else None
    layout = layout_of(path, root) if path is not None else None
    if skill and path is None:
        problems.append("skill %s not found in nested, one-folder or flat layout" % skill)
    return {"schedule": name, "skill": skill, "path": str(path) if path else None,
            "layout": layout, "cron": cron, "cron_label": cron_label,
            "reactive": reactive, "events": events, "problems": problems}


def check_skill_schedule(root):
    """Validate a root; return (results, problems)."""
    root = Path(root)
    problems = []
    results = []
    yml = root / "aeon.yml"
    if not yml.is_file():
        return [], ["aeon.yml not found in %s" % root]
    schedules = parse_schedules(yml.read_text(encoding="utf-8", errors="replace"))
    if not schedules:
        problems.append("aeon.yml has no schedules")
    for schedule in schedules:
        result = check_schedule(root, schedule)
        results.append(result)
        problems.extend(result["problems"])
    return results, problems


def validate(root):
    """Alias for check_skill_schedule."""
    return check_skill_schedule(root)


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) != 1:
        print("usage: python3 aeon_skill_schedule_checker.py <checkout-or-fixture>")
        return 2
    root = Path(args[0])
    if not root.is_dir():
        print("not a directory: %s" % root)
        return 1
    results, problems = check_skill_schedule(root)
    for r in results:
        status = "OK" if not r["problems"] else "PROBLEM"
        print("%s schedule=%s skill=%s layout=%s cron_label=%s reactive=%s"
              % (status, r["schedule"], r["skill"], r["layout"],
                 r["cron_label"], r["reactive"]))
    if problems:
        for p in problems:
            print("PROBLEM: " + p)
        print("aeon_skill_schedule_checker: %d problem(s)" % len(problems))
        return 1
    print("aeon_skill_schedule_checker: %d schedule(s), 0 problem(s)" % len(results))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
