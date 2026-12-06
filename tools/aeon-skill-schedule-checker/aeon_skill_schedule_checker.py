#!/usr/bin/env python3
"""Offline checker for aeon skill schedules (stdlib only).

Reads <root>/aeon.yml, resolves each schedule's skill in any of
the three layouts (skills/<name>/SKILL.md nested,
<name>/SKILL.md one-folder, skill-<name>.md flat), and allows a
schedule with a cron (FACT) or a reactive schedule (events
without cron; absent cron labelled UNKNOWN). A schedule with
neither, or with an unknown/bad skill, is a problem.

Usage:
  python3 aeon_skill_schedule_checker.py <root>
  python3 aeon_skill_schedule_checker.py --json <root>
  python3 aeon_skill_schedule_checker.py <root> --json

--json prints one stable JSON object to stdout:
{"ok": bool, "results": [...], "problems": [...]}
with sorted keys and indent 2. Exit codes: 0 ok, 1 problems or
missing directory, 2 no argument. Without --json the plain text
output is unchanged. No network; publishes, posts, uploads
nothing.
"""
import json
import sys
from pathlib import Path


def _unquote(value):
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        return value[1:-1]
    return value


def _parse_events(value):
    value = value.strip()
    if value.startswith("[") and value.endswith("]"):
        inner = value[1:-1].strip()
        if not inner:
            return []
        return [_unquote(part) for part in inner.split(",") if part.strip()]
    if value:
        return [_unquote(value)]
    return []


def parse_schedules(text):
    """Parse the synthetic subset of aeon.yml used here.

    Returns a list of dicts with keys name, skill, cron (str or
    None), reactive (bool) and events (list of str).
    """
    schedules = []
    current = None
    in_reactive = False
    for raw in text.splitlines():
        line = raw.rstrip()
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or stripped == "schedules:":
            continue
        if stripped.startswith("- ") and (len(line) - len(line.lstrip())) <= 2:
            current = {"name": "", "skill": "", "cron": None,
                       "reactive": False, "events": []}
            schedules.append(current)
            in_reactive = False
            stripped = stripped[2:].strip()
            if not stripped:
                continue
        if current is None:
            continue
        if ":" not in stripped:
            continue
        key, _, value = stripped.partition(":")
        key = key.strip()
        value = value.strip()
        indent = len(line) - len(line.lstrip())
        if key == "name" and indent <= 4:
            current["name"] = _unquote(value)
            in_reactive = False
        elif key == "skill":
            current["skill"] = _unquote(value)
            in_reactive = False
        elif key == "cron":
            current["cron"] = _unquote(value) or None
            in_reactive = False
        elif key == "reactive":
            current["reactive"] = True
            in_reactive = True
            if value:
                current["events"] = _parse_events(value) if value.startswith("[") else []
        elif key == "events":
            current["events"] = _parse_events(value)
            in_reactive = False
        elif stripped.startswith("- ") and in_reactive:
            current["events"].append(_unquote(stripped[2:].strip()))
    return schedules


def _valid_skill_name(name):
    return bool(name) and "/" not in name and "\\" not in name and not name.startswith(".")


_LAYOUTS = (
    ("nested", lambda root, name: root / "skills" / name / "SKILL.md"),
    ("one-folder", lambda root, name: root / name / "SKILL.md"),
    ("flat", lambda root, name: root / ("skill-" + name + ".md")),
)


def find_skill(root, name):
    root = Path(root)
    if not _valid_skill_name(name):
        return None
    for _layout, builder in _LAYOUTS:
        candidate = builder(root, name)
        if candidate.is_file():
            return candidate
    return None


def layout_of(path, root):
    path = Path(path)
    root = Path(root)
    try:
        rel = path.relative_to(root)
    except ValueError:
        return "unknown"
    parts = rel.parts
    if len(parts) == 3 and parts[0] == "skills":
        return "nested"
    if len(parts) == 2 and parts[1] == "SKILL.md":
        return "one-folder"
    if len(parts) == 1 and parts[0].startswith("skill-") and parts[0].endswith(".md"):
        return "flat"
    return "unknown"


def check_skill_schedule(root):
    root = Path(root)
    results = []
    problems = []
    yml = root / "aeon.yml"
    if not root.is_dir():
        return [], ["not a directory: %s" % root]
    if not yml.is_file():
        return [], ["missing aeon.yml: %s" % yml]
    schedules = parse_schedules(yml.read_text(encoding="utf-8"))
    if not schedules:
        return [], ["no schedules in %s" % yml]
    for schedule in schedules:
        name = schedule.get("name") or "(unnamed)"
        skill = schedule.get("skill") or ""
        found = find_skill(root, skill) if skill else None
        if found is None:
            problems.append(
                "schedule %s: skill %r not found in any layout" % (name, skill))
            continue
        layout = layout_of(found, root)
        cron = schedule.get("cron")
        reactive = bool(schedule.get("reactive"))
        results.append({
            "schedule": name,
            "skill": skill,
            "layout": layout,
            "cron": cron,
            "cron_label": "FACT" if cron else "UNKNOWN",
            "reactive": reactive,
            "events": list(schedule.get("events") or []),
            "checker_status": "OK",
        })
        if not cron and not reactive:
            problems.append(
                "schedule %s: neither cron nor reactive" % name)
    return results, problems


# Backwards-friendly aliases for callers using other names.
check = check_skill_schedule
build_report = check_skill_schedule


def _format_text(results, problems):
    lines = []
    for r in results:
        lines.append(
            "%s layout=%s cron=%r cron_label=%s reactive=%s events=%s checker_status=%s"
            % (r["schedule"], r["layout"], r["cron"] or "", r["cron_label"],
               str(r["reactive"]).lower(), ",".join(r["events"]) or "(empty)",
               r["checker_status"]))
    for problem in problems:
        lines.append("PROBLEM %s" % problem)
    if not lines:
        lines.append("no results")
    return "\n".join(lines)


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    want_json = "--json" in args
    args = [a for a in args if a != "--json"]
    if not args:
        if want_json:
            print(json.dumps({"ok": False, "results": [],
                              "problems": ["usage: aeon_skill_schedule_checker.py [--json] <root>"]},
                             sort_keys=True, indent=2))
        else:
            print("usage: aeon_skill_schedule_checker.py [--json] <root>", file=sys.stderr)
        return 2
    root = args[0]
    results, problems = check_skill_schedule(root)
    ok = not problems
    if want_json:
        payload = {"ok": ok, "results": results, "problems": problems}
        print(json.dumps(payload, sort_keys=True, indent=2))
    else:
        print(_format_text(results, problems))
        for problem in problems:
            print("PROBLEM %s" % problem, file=sys.stderr) if False else None
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
