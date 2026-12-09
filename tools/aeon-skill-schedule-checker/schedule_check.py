#!/usr/bin/env python3
"""Offline aeon skill schedule-order checker (stdlib only, no network).

Rule checked (per aeon scheduler, first-match wins):
- a day-specific skill must come BEFORE a daily skill, otherwise the
  daily skill matches every day first and shadows it;
- heartbeat must be last.
Also flags duplicate skill names and duplicate heartbeat skills.

Usage:
  python3 schedule_check.py schedule.json
  python3 schedule_check.py --json schedule.json
  python3 schedule_check.py --fix schedule.json
  python3 schedule_check.py --names monday-only,daily,heartbeat
  python3 schedule_check.py -            (reads JSON from stdin)
Input JSON: a list of strings ("daily", "monday-only", "heartbeat")
or objects ({"name": "monday-only", "kind": "day-specific"} /
{"name": "mon", "days": ["monday"]} / {"name": "heartbeat", "kind": "heartbeat"}).
Exit 0 = order ok, 1 = issues found, 2 = bad usage / unreadable / invalid input.
--fix (opt-in): print the suggested corrected order (day-specific, daily,
other, heartbeat; stable within groups) one name per line to stdout,
exit 0 if the input order is already correct else 1. Takes precedence
over --json/text output when given. Without --fix behaviour is unchanged.
UNTESTED until the host self-test runs.
"""
import json
import sys
from pathlib import Path

USAGE = "usage: schedule_check.py [--json] [--fix] <schedule.json | -> | --names a,b,c>"
DAYS = ("monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday")
OTHER = "other"


def infer_kind(name, raw_kind=None, has_days=False):
    n = (name or "").strip().casefold()
    k = (raw_kind or "").strip().casefold().replace("-", "_")
    if k == "heartbeat" or n == "heartbeat" or n.startswith("heartbeat"):
        return "heartbeat"
    if k in ("daily", "everyday", "every_day", "every") or n == "daily":
        return "daily"
    if has_days or k in ("day_specific", "specific", "weekday", "weekly") or "day" in k:
        return "day-specific"
    if any(d in n for d in DAYS):
        return "day-specific"
    return OTHER


def parse_skill(entry):
    """Return {name, kind} or raise ValueError with a plain message."""
    if isinstance(entry, str):
        name = entry.strip()
        if not name:
            raise ValueError("empty skill name")
        return {"name": name, "kind": infer_kind(name)}
    if isinstance(entry, dict):
        name = str(entry.get("name") or entry.get("id") or "").strip()
        if not name:
            raise ValueError("skill object without a name/id: %r" % (entry,))
        raw_kind = entry.get("kind") or entry.get("type") or entry.get("schedule")
        has_days = bool(entry.get("days") or entry.get("day"))
        return {"name": name, "kind": infer_kind(name, raw_kind, has_days)}
    raise ValueError("skill entry must be a string or object: %r" % (entry,))


def parse_schedule(data):
    if isinstance(data, dict):
        data = data.get("skills") or data.get("schedule") or data.get("order")
    if not isinstance(data, list) or not data:
        raise ValueError("schedule must be a non-empty JSON list of skills")
    return [parse_skill(e) for e in data]


def suggested_order(skills):
    rank = {"day-specific": 0, "daily": 1, OTHER: 2, "heartbeat": 3}
    # Stable sort: relative order within a kind is preserved.
    return [s["name"] for s in sorted(skills, key=lambda s: rank[s["kind"]])]


def check_schedule(skills):
    """skills: list of {name, kind}. Returns {ok, issues, order, suggested_order}."""
    issues = []
    seen = {}
    heartbeats = []
    for i, s in enumerate(skills):
        key = s["name"].casefold()
        if key in seen:
            issues.append({"code": "duplicate", "skill": s["name"], "index": i,
                           "first_index": seen[key],
                           "message": "duplicate skill '%s' at index %d (first at %d)" % (s["name"], i, seen[key])})
        else:
            seen[key] = i
        if s["kind"] == "heartbeat":
            heartbeats.append(i)
    if len(heartbeats) > 1:
        issues.append({"code": "duplicate_heartbeat", "skill": skills[heartbeats[1]]["name"],
                       "index": heartbeats[1], "indexes": heartbeats,
                       "message": "multiple heartbeat skills at indexes %s; only one heartbeat may run, last" % (heartbeats,)})
    for i in heartbeats:
        if i != len(skills) - 1:
            after = [s["name"] for s in skills[i + 1:]]
            issues.append({"code": "heartbeat_not_last", "skill": skills[i]["name"], "index": i,
                           "after": after,
                           "message": "heartbeat '%s' is not last (index %d of %d); skills after it: %s" % (skills[i]["name"], i, len(skills) - 1, ", ".join(after))})
    for j, s in enumerate(skills):
        if s["kind"] != "day-specific":
            continue
        for i in range(j):
            if skills[i]["kind"] == "daily":
                issues.append({"code": "shadowed", "skill": s["name"], "index": j,
                               "shadowed_by": skills[i]["name"], "by_index": i,
                               "message": "'%s' (day-specific) is shadowed by '%s' (daily) at index %d; daily matches first every day" % (s["name"], skills[i]["name"], i)})
                break
    return {"ok": not issues, "issues": issues,
            "order": [s["name"] for s in skills],
            "kinds": [s["kind"] for s in skills],
            "suggested_order": suggested_order(skills)}


def check_data(data):
    return check_schedule(parse_schedule(data))


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    json_mode = "--json" in args
    fix_mode = "--fix" in args
    args = [a for a in args if a not in ("--json", "--fix")]
    data = None
    try:
        if args and args[0] == "--names":
            if len(args) != 2 or not args[1].strip():
                print(USAGE, file=sys.stderr); return 2
            names = [p.strip() for p in args[1].split(",")]
            if any(not n for n in names):
                print(USAGE, file=sys.stderr); return 2
            data = names
        elif len(args) == 1 and args[0] == "-":
            data = json.loads(sys.stdin.read())
        elif len(args) == 1 and not args[0].startswith("-"):
            path = Path(args[0])
            if not path.is_file():
                print("error: missing file %s" % args[0], file=sys.stderr); return 2
            data = json.loads(path.read_text(encoding="utf-8"))
        else:
            print(USAGE, file=sys.stderr); return 2
        result = check_data(data)
    except (ValueError, KeyError, TypeError) as exc:
        # json.JSONDecodeError is a ValueError subclass.
        print("error: %s" % exc, file=sys.stderr); return 2
    if fix_mode:
        for name in result["suggested_order"]:
            print(name)
    elif json_mode:
        print(json.dumps(result, sort_keys=True, indent=2))
    elif result["ok"]:
        print("OK: " + " -> ".join(result["order"]))
    else:
        for issue in result["issues"]:
            print("FAIL %s: %s" % (issue["code"], issue["message"]))
        print("expected: " + " -> ".join(result["suggested_order"]))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
