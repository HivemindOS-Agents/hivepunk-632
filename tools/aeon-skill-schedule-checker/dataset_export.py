#!/usr/bin/env python3
"""Dataset-ready export built from snapshot_report.py output.

Offline, stdlib only. Dataset name: aeon-skill-schedule-pinned-fixtures
(new name; nothing is published by this script).

Rows come from snapshot_report.build_report(): for the pinned
fixtures when no argument is given, or for a checkout directory
when one is given. Every row preserves its label and source:

- FACT: a skill or schedule entry (or a cron) copied from the
  parsed source.
- DERIVED: a count computed from FACT entries.
- UNKNOWN: a value not proven, e.g. the absent cron of a reactive
  schedule (detail stays empty, never 0 and never guessed).

Added columns: dataset, pinned_commit, label_definition.

Run: python3 dataset_export.py [checkout_dir]
Output: JSONL on stdout. Exit 0 if no problems, else 1.
"""
import csv
import io
import json
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
import aeon_skill_schedule_checker as chk  # noqa: E402
import snapshot_report as rep  # noqa: E402

DATASET_NAME = "aeon-skill-schedule-pinned-fixtures"
PINNED_COMMIT = chk.PINNED_COMMIT
LABEL_DEFINITIONS = {
    "FACT": "copied from the parsed source (skill, schedule or cron)",
    "DERIVED": "count computed from FACT entries",
    "UNKNOWN": "not proven in source; detail empty, never guessed",
}
FIELDS = ["dataset", "pinned_commit", "kind", "name", "label",
          "label_definition", "detail", "source"]


def build_dataset(root=None):
    """Return (rows, problems). root=None uses the pinned fixtures."""
    rows, problems = rep.build_report(root)
    out = []
    for r in rows:
        out.append({
            "dataset": DATASET_NAME,
            "pinned_commit": PINNED_COMMIT,
            "kind": r.get("kind", ""),
            "name": r.get("name", ""),
            "label": r.get("label", ""),
            "label_definition": LABEL_DEFINITIONS.get(r.get("label", ""), ""),
            "detail": r.get("detail", ""),
            "source": r.get("source", ""),
        })
    return out, problems


def render_jsonl(rows):
    return "".join(json.dumps(r, sort_keys=False) + "\n" for r in rows)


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
    rows, problems = build_dataset(root)
    sys.stdout.write(render_jsonl(rows))
    return 0 if not problems else 1


if __name__ == "__main__":
    raise SystemExit(main())
