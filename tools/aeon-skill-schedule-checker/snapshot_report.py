#!/usr/bin/env python3
"""Labelled snapshot report for the Aeon skill/schedule checker.

Offline, stdlib only. Reuses aeon_skill_schedule_checker to read either
a checkout directory (scan_snapshot) or the pinned embedded fixtures,
then emits report rows:

- FACT: a skill or schedule entry copied from the parsed source.
- DERIVED: a count computed from FACT entries.
- UNKNOWN: a value not proven, e.g. the absent cron of a reactive
  schedule (stored empty, never 0 and never guessed).

Run: python3 snapshot_report.py [checkout_dir]
Without an argument it reports on the pinned fixtures.
"""
import csv
import io
import json
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
import aeon_skill_schedule_checker as chk  # noqa: E402

FIELDS = ["kind", "name", "label", "detail", "source"]


def _rows_from(skills, schedules, problems, source):
    rows = []
    for s in skills:
        rows.append({"kind": "skill", "name": s.get("name", ""), "label": "FACT",
                     "detail": s.get("description", ""), "source": source})
    for sch in schedules:
        typ = sch.get("type", "")
        rows.append({"kind": "schedule", "name": sch.get("name", ""), "label": "FACT",
                     "detail": typ, "source": source})
        if typ == "reactive":
            rows.append({"kind": "schedule_cron", "name": sch.get("name", ""),
                         "label": "UNKNOWN", "detail": "",
                         "source": "reactive schedule carries no cron"})
        elif sch.get("cron"):
            rows.append({"kind": "schedule_cron", "name": sch.get("name", ""),
                         "label": "FACT", "detail": sch.get("cron", ""),
                         "source": source})
        else:
            rows.append({"kind": "schedule_cron", "name": sch.get("name", ""),
                         "label": "UNKNOWN", "detail": "",
                         "source": "no cron in source"})
    rows.append({"kind": "count", "name": "skills", "label": "DERIVED",
                 "detail": str(len(skills)), "source": source})
    rows.append({"kind": "count", "name": "schedules", "label": "DERIVED",
                 "detail": str(len(schedules)), "source": source})
    rows.append({"kind": "count", "name": "problems", "label": "DERIVED",
                 "detail": str(len(problems)), "source": source})
    return rows


def build_report(root=None):
    """Return (rows, problems). root=None uses the pinned fixtures."""
    if root is None:
        schedules, problems = chk.parse_aeon_yml(chk.GOOD_YML)
        problems = list(problems) + chk.check_all(chk.GOOD_YML, chk.GOOD_SKILLS)
        return _rows_from(chk.GOOD_SKILLS, schedules, problems, "pinned fixtures"), problems
    result, problems = chk.scan_snapshot(root)
    return _rows_from(result["skills"], result["schedules"], problems,
                      result.get("aeon_yml") or str(root)), problems


def render_json(rows):
    return json.dumps(rows, indent=2) + "\n"


def render_csv(rows):
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=FIELDS)
    writer.writeheader()
    for r in rows:
        writer.writerow({k: r.get(k, "") for k in FIELDS})
    return buf.getvalue()


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    root = argv[0] if argv else None
    rows, problems = build_report(root)
    sys.stdout.write(render_json(rows))
    return 0 if not problems else 1


if __name__ == "__main__":
    raise SystemExit(main())
