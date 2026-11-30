#!/usr/bin/env python3
"""Offline loader/renderer for data/checklist.csv. Run alone, no network.

Usage:
  python3 checklist_rows.py
  python3 checklist_rows.py --csv data/checklist.csv

Exit 0 ok, 1 a row breaks the labelling/source rule, 2 CSV unreadable.
UNKNOWN cells must be empty and carry wording in notes; FACT cells must have
a value. Every row must cite ISSUE_URL exactly as its source - a wrong URL,
an empty source, or a row with no issue source is rejected.
"""
import argparse
import csv
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
TITLE = "OpenDesign 9552 Windows MCP repro checklist"
ISSUE_URL = "https://github.com/nexu-io/open-design/issues/9552"
COLUMNS = ["step_no", "action", "observed", "observed_label", "expected", "expected_label", "notes", "source"]
LABELS = ("FACT", "UNKNOWN")


class CsvError(Exception):
    pass


def cell(row, name):
    value = row.get(name, "")
    return "" if value is None else str(value).strip()


def load_rows(path):
    p = Path(path)
    try:
        fh = p.open("r", newline="", encoding="utf-8")
    except OSError as exc:
        raise CsvError(str(exc))
    with fh:
        reader = csv.DictReader(fh)
        if reader.fieldnames is None:
            raise CsvError("CSV has no header")
        missing = [c for c in COLUMNS if c not in reader.fieldnames]
        if missing:
            raise CsvError("CSV missing columns: %s" % ", ".join(missing))
        rows = [dict(r) for r in reader]
    if not rows:
        raise CsvError("CSV has no data rows")
    return rows


def _check_cell(problems, row, value_name, label_name, step):
    label = cell(row, label_name)
    value = cell(row, value_name)
    if label not in LABELS:
        problems.append("step %s: %s must be FACT or UNKNOWN, got %r" % (step, label_name, label))
        return
    if label == "FACT" and not value:
        problems.append("step %s: FACT %s must not be empty" % (step, value_name))
    if label == "UNKNOWN" and value:
        problems.append("step %s: UNKNOWN %s must be empty, got %r" % (step, value_name, value))


def validate_rows(rows):
    problems = []
    if not rows:
        return ["no rows"]
    for idx, row in enumerate(rows, 1):
        step = cell(row, "step_no") or str(idx)
        if cell(row, "step_no") != str(idx):
            problems.append("row %d: step_no must be %d, got %r" % (idx, idx, cell(row, "step_no")))
        if not cell(row, "action"):
            problems.append("step %s: action must not be empty" % step)
        _check_cell(problems, row, "observed", "observed_label", step)
        _check_cell(problems, row, "expected", "expected_label", step)
        source = cell(row, "source")
        if not source:
            problems.append("step %s: row has no issue source" % step)
        elif source != ISSUE_URL:
            problems.append("step %s: source must be %s, got %r" % (step, ISSUE_URL, source))
    return problems


def render_card(rows):
    lines = ["# " + TITLE, "", "Source issue: " + ISSUE_URL, "", "## FACT", ""]
    for r in rows:
        if "FACT" in (cell(r, "observed_label"), cell(r, "expected_label")):
            lines.append("- step %s: %s" % (cell(r, "step_no"), cell(r, "action")))
    lines += ["", "## UNKNOWN", ""]
    for r in rows:
        if "UNKNOWN" in (cell(r, "observed_label"), cell(r, "expected_label")):
            note = cell(r, "notes")
            lines.append("- step %s: %s%s" % (cell(r, "step_no"), cell(r, "action"), (" - " + note) if note else ""))
    lines += ["", "## What could not be checked", "", "- No window-process exit code is recorded (step 11).", "- Whether the window process died or was only hidden is not stated (step 12).", "- Whether related issues #9237 and #7154 share the same cause is not stated (step 13).", "", "Related issues: #9237 and #7154.", ""]
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Render/validate the repro checklist offline.")
    ap.add_argument("--csv", default=str(BASE / "data" / "checklist.csv"))
    args = ap.parse_args(argv)
    try:
        rows = load_rows(args.csv)
    except CsvError as exc:
        print("FAIL CSV unreadable: %s" % exc)
        print("EXIT=2")
        return 2
    problems = validate_rows(rows)
    if problems:
        for p in problems:
            print("FAIL " + p)
        print("EXIT=1")
        return 1
    print(render_card(rows))
    print("EXIT=0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
