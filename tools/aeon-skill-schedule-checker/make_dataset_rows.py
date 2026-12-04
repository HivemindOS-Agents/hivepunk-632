#!/usr/bin/env python3
"""Generate dataset_rows.csv from the mini-aeon fixtures (stdlib only).

Run from the tool folder: python3 make_dataset_rows.py [--output PATH]
Check mode: python3 make_dataset_rows.py --check
Exit 0 if the generated rows match the committed CSV (--check)
or were written (--output / default). Publishes, posts and
uploads nothing; reads only local fixture files.

Sources (all local, synthetic):
  fixtures/mini-aeon/aeon.yml            schedules (FACT)
  fixtures/mini-aeon/skill-demo-skill.md flat skill file (FACT)
  pinned commit 43516abfa6ed578c3ff40f740b7279f3a0bd7823

Labels kept: FACT (directly observed), DERIVED (computed from
FACT, e.g. the nested/one-folder layout rows), UNKNOWN (the
absent cron of a reactive schedule). The documented reactive
schedule (events without cron) is allowed: it validates OK
with cron_label UNKNOWN and empty cron. A schedule with
neither cron nor reactive gets checker_status PROBLEM.
No coin or token content is included.

UNTESTED as of the step that wrote this file: it has never
been run; the host output in the inputs covers the previous
26-check self_test version only. Its output must be
confirmed by running self_test.py (which checks regenerated
rows against the committed CSV) before it is claimed.
"""
import argparse
import csv
import re
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
PINNED = "43516abfa6ed578c3ff40f740b7279f3a0bd7823"
FIELDS = ["row_id", "schedule", "skill", "layout", "cron",
          "cron_label", "reactive", "events", "checker_status",
          "pinned_commit", "source", "source_label"]
FLAT_SOURCE = "fixtures/mini-aeon/aeon.yml"
DERIVED_SOURCE = "self_test synthetic temporary fixture"


def parse_schedules(text):
    """Parse the documented schedules subset of aeon.yml."""
    schedules = []
    current = None
    in_reactive = False
    for raw in text.splitlines():
        line = raw.rstrip()
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if stripped.startswith("- name:"):
            current = {"name": stripped.split(":", 1)[1].strip(),
                       "skill": "", "cron": None, "reactive": False,
                       "events": []}
            schedules.append(current)
            in_reactive = False
            continue
        if current is None:
            continue
        if stripped.startswith("skill:"):
            current["skill"] = stripped.split(":", 1)[1].strip()
            in_reactive = False
        elif stripped.startswith("cron:"):
            value = stripped.split(":", 1)[1].strip().strip('"').strip("'")
            current["cron"] = value or None
            in_reactive = False
        elif stripped == "reactive:":
            current["reactive"] = True
            in_reactive = True
        elif in_reactive and stripped.startswith("events:"):
            value = stripped.split(":", 1)[1].strip()
            inner = value.strip("[]")
            current["events"] = [e.strip().strip('"').strip("'")
                                 for e in inner.split(",") if e.strip()] if inner else []
    return schedules


def skill_name_and_layout(fixture_root):
    """(name, layout) from the committed flat skill file, or (None, None)."""
    fixture_root = Path(fixture_root)
    for path in sorted(fixture_root.glob("skill-*.md")):
        text = path.read_text(encoding="utf-8", errors="replace")
        match = re.search(r"^name:\s*(\S+)\s*$", text, re.M)
        if match:
            return match.group(1), "flat"
    return None, None


def _row(row_id, schedule, layout, source, source_label, skill_ok):
    cron = schedule.get("cron")
    reactive = bool(schedule.get("reactive"))
    events = schedule.get("events") or []
    cron_label = "FACT" if cron else "UNKNOWN"
    ok = skill_ok and bool(cron or reactive)
    return {
        "row_id": str(row_id),
        "schedule": schedule.get("name", ""),
        "skill": schedule.get("skill", ""),
        "layout": layout,
        "cron": cron or "",
        "cron_label": cron_label,
        "reactive": "true" if reactive else "false",
        "events": ",".join(events),
        "checker_status": "OK" if ok else "PROBLEM",
        "pinned_commit": PINNED,
        "source": source,
        "source_label": source_label,
    }


def generate_rows(base=None):
    """Dataset rows (list of dicts, string values) from fixtures."""
    base = Path(base) if base is not None else BASE
    fixture_root = base / "fixtures" / "mini-aeon"
    yml_text = (fixture_root / "aeon.yml").read_text(encoding="utf-8")
    schedules = parse_schedules(yml_text)
    skill, layout = skill_name_and_layout(fixture_root)
    rows = []
    row_id = 1
    # FACT rows: the committed flat fixture, as observed.
    for sched in schedules:
        skill_ok = skill is not None and sched.get("skill") == skill
        rows.append(_row(row_id, sched, layout or "flat",
                         FLAT_SOURCE, "FACT", skill_ok))
        row_id += 1
    # DERIVED rows: same schedules under the other two layouts.
    for other in ("nested", "one-folder"):
        for sched in schedules:
            rows.append(_row(row_id, sched, other,
                             DERIVED_SOURCE, "DERIVED", True))
            row_id += 1
    return rows


def rows_to_csv_text(rows):
    import io
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=FIELDS, lineterminator="\n")
    writer.writeheader()
    for row in rows:
        writer.writerow(row)
    return buf.getvalue()


def main(argv=None):
    parser = argparse.ArgumentParser(description="Generate dataset_rows.csv")
    parser.add_argument("--output", default=None,
                        help="output path (default: dataset_rows.csv)")
    parser.add_argument("--check", action="store_true",
                        help="compare generated rows with committed CSV")
    args = parser.parse_args(argv)
    rows = generate_rows()
    generated = rows_to_csv_text(rows)
    if args.check:
        committed_path = BASE / "dataset_rows.csv"
        committed = committed_path.read_text(encoding="utf-8")
        if generated == committed:
            print("make_dataset_rows: regenerated rows match committed CSV (%d row(s))" % len(rows))
            return 0
        print("make_dataset_rows: regenerated rows DIFFER from committed CSV")
        return 1
    out = Path(args.output) if args.output else BASE / "dataset_rows.csv"
    out.write_text(generated, encoding="utf-8")
    print("make_dataset_rows: wrote %d row(s) to %s" % (len(rows), out))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
