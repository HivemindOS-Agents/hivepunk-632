#!/usr/bin/env python3
"""Offline checker for Aeon skills and aeon.yml schedules. Stdlib only, no network.

Pinned upstream: aeonfun/aeon@43516abfa6ed578c3ff40f740b7279f3a0bd7823
https://github.com/aeonfun/aeon/tree/43516abfa6ed578c3ff40f740b7279f3a0bd7823

The fixtures below are synthetic samples in the documented shape, labelled
with that commit; they were NOT fetched from the live snapshot in the step
that wrote this file. The parser covers a documented subset of aeon.yml:

    schedules:
      - name: nightly-review
        skill: review
        type: cron
        cron: "0 2 * * *"
      - name: on-issue
        skill: triage
        type: reactive
        events: [issue, comment]

    schedules:
      - name: watcher
        skill: watcher
        type: interval
        every_minutes: 30

Reactive schedules are ALLOWED: a reactive schedule must name at least
one event and must not require a cron expression. Skills are dicts
{name, description} parsed from SKILL.md frontmatter by parse_skill_md.
"""
import re

PINNED_COMMIT = "43516abfa6ed578c3ff40f740b7279f3a0bd7823"
PINNED_REPO = "https://github.com/aeonfun/aeon"

VALID_TYPES = ("cron", "interval", "reactive")

# --- Pinned fixtures (synthetic, in documented shape, labelled by commit) ---
GOOD_YML = """# fixture pinned to aeonfun/aeon@43516abfa6ed578c3ff40f740b7279f3a0bd7823
schedules:
  - name: nightly-review
    skill: review
    type: cron
    cron: "0 2 * * *"
  - name: on-issue
    skill: triage
    type: reactive
    events: [issue, comment]
  - name: watcher
    skill: watcher
    type: interval
    every_minutes: 30
"""

GOOD_SKILLS = [
    {"name": "review", "description": "Reviews pull requests."},
    {"name": "triage", "description": "Triages new issues reactively."},
    {"name": "watcher", "description": "Watches the repository on an interval."},
]

GOOD_SKILL_MD = """---
name: triage
description: Triages new issues reactively.
---
# Triage
"""

# --- Cron ---
_CRON_BOUNDS = [(0, 59), (0, 23), (1, 31), (1, 12), (0, 7)]
_CRON_TOKEN = re.compile(r"^(\*|\d+)([-/]\d+)?$")


def validate_cron(expr):
    """Return a problem string, or '' if expr is a valid 5-field cron."""
    if not isinstance(expr, str) or not expr.strip():
        return "missing cron expression"
    fields = expr.strip().split()
    if len(fields) != 5:
        return "cron must have 5 fields, got %d" % len(fields)
    for i, field in enumerate(fields):
        lo, hi = _CRON_BOUNDS[i]
        for part in field.split(","):
            if not _CRON_TOKEN.match(part):
                return "bad cron token %r in field %d" % (part, i + 1)
            nums = [int(x) for x in re.findall(r"\d+", part)]
            for n in nums:
                if n < lo or n > hi:
                    return "cron value %d out of range %d-%d in field %d" % (n, lo, hi, i + 1)
    return ""


# --- aeon.yml subset parser ---
def _strip_quotes(v):
    v = v.strip()
    if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
        return v[1:-1]
    return v


def _parse_events_inline(v):
    v = v.strip()
    if v.startswith("[") and v.endswith("]"):
        inner = v[1:-1].strip()
        if not inner:
            return []
        return [_strip_quotes(x) for x in inner.split(",") if x.strip()]
    return [_strip_quotes(v)] if v else []


def parse_aeon_yml(text):
    """Parse the schedules subset. Returns (schedules, problems).

    Each schedule is a dict with name/skill/type plus cron/events/
    every_minutes when present. Unknown top-level structure is a problem.
    """
    problems = []
    schedules = []
    current = None
    in_schedules = False
    seen_schedules_key = False
    pending_events = False
    for lineno, raw in enumerate(text.splitlines(), 1):
        line = raw.rstrip()
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if stripped == "schedules:":
            in_schedules = True
            seen_schedules_key = True
            continue
        if not in_schedules:
            problems.append("line %d: content before 'schedules:'" % lineno)
            continue
        if stripped.startswith("- "):
            current = {}
            schedules.append(current)
            pending_events = False
            rest = stripped[2:].strip()
            if not rest:
                problems.append("line %d: empty schedule entry" % lineno)
                current = schedules[-1]
                continue
            if ":" not in rest:
                problems.append("line %d: bad schedule entry %r" % (lineno, rest))
                continue
            key, _, val = rest.partition(":")
            current[key.strip()] = _strip_quotes(val)
            continue
        if current is None:
            problems.append("line %d: field before any schedule entry" % lineno)
            continue
        if pending_events and stripped.startswith("- "):
            current.setdefault("events", []).append(_strip_quotes(stripped[2:]))
            continue
        pending_events = False
        if ":" not in stripped:
            problems.append("line %d: bad field %r" % (lineno, stripped))
            continue
        key, _, val = stripped.partition(":")
        key = key.strip()
        val = val.strip()
        if key == "events" and not val:
            current["events"] = []
            pending_events = True
        elif key == "events":
            current["events"] = _parse_events_inline(val)
        elif key == "every_minutes":
            try:
                current[key] = int(val)
            except ValueError:
                problems.append("line %d: every_minutes is not an integer" % lineno)
                current[key] = val
        else:
            current[key] = _strip_quotes(val)
    if not seen_schedules_key:
        problems.append("missing 'schedules:' key")
    return schedules, problems


# --- Skills ---
def parse_skill_md(text):
    """Parse SKILL.md frontmatter. Returns (skill_dict, problems)."""
    problems = []
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}, ["skill file missing opening --- frontmatter"]
    end = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end = i
            break
    if end is None:
        return {}, ["skill frontmatter is not closed"]
    skill = {}
    for line in lines[1:end]:
        if ":" in line:
            k, _, v = line.partition(":")
            skill[k.strip()] = _strip_quotes(v)
    if not skill.get("name"):
        problems.append("skill missing name")
    if not skill.get("description"):
        problems.append("skill missing description")
    return skill, problems


def check_skills(skills):
    """Validate a list of {name, description} skill dicts."""
    problems = []
    seen = set()
    for s in skills:
        name = (s.get("name") or "").strip()
        desc = (s.get("description") or "").strip()
        if not name:
            problems.append("skill with empty name")
            continue
        if name in seen:
            problems.append("duplicate skill name: %s" % name)
        seen.add(name)
        if not desc:
            problems.append("skill %s missing description" % name)
    return problems


# --- Schedules ---
def check_schedules(schedules, skills):
    problems = []
    skill_names = {s.get("name") for s in skills}
    seen = set()
    for s in schedules:
        label = s.get("name") or "<unnamed>"
        name, skill, typ = s.get("name"), s.get("skill"), s.get("type")
        if not name:
            problems.append("schedule with empty name")
        elif name in seen:
            problems.append("duplicate schedule name: %s" % name)
        if name:
            seen.add(name)
        if skill not in skill_names:
            problems.append("schedule %s references unknown skill %r" % (label, skill))
        if typ not in VALID_TYPES:
            problems.append("schedule %s has invalid type %r (want cron/interval/reactive)" % (label, typ))
            continue
        if typ == "cron":
            err = validate_cron(s.get("cron", ""))
            if err:
                problems.append("schedule %s: %s" % (label, err))
        elif typ == "interval":
            ev = s.get("every_minutes")
            if not isinstance(ev, int) or ev <= 0:
                problems.append("schedule %s: interval needs positive every_minutes" % label)
        elif typ == "reactive":
            # Documented reactive schedule is allowed: it needs events,
            # and it must NOT be required to carry a cron expression.
            events = s.get("events") or []
            if not events:
                problems.append("schedule %s: reactive schedule needs at least one event" % label)
    return problems


def check_all(yml_text, skills):
    """Full offline check. Returns a list of problems; [] means OK."""
    schedules, problems = parse_aeon_yml(yml_text)
    return problems + check_skills(skills) + check_schedules(schedules, skills)


if __name__ == "__main__":
    found = check_all(GOOD_YML, GOOD_SKILLS)
    print("pinned fixture problems:", found)
    raise SystemExit(0 if not found else 1)
