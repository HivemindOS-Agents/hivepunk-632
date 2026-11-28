#!/usr/bin/env python3
"""Load and render the opendesign-9552-repro-checklist rows. Offline only:
no network, no upload. Run it with no arguments to print the card body.

Usage:
  python3 checklist_rows.py                 # print the generated card body
  python3 checklist_rows.py --csv other.csv # use another CSV

Exit codes: 0 ok, 1 a row breaks the labelling rule, 2 CSV unreadable.
"""
import argparse
import csv
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
DEFAULT_CSV = BASE / "data" / "checklist.csv"
TITLE = "opendesign-9552-repro-checklist"
ISSUE_URL = "https://github.com/nexu-io/open-design/issues/9552"
RELATED = ("#9237", "#7154")
COLUMNS = (
    "step_no",
    "action",
    "observed",
    "observed_label",
    "expected",
    "expected_label",
    "notes",
    "source",
)
ALLOWED_LABELS = ("FACT", "UNKNOWN")


class CsvError(Exception):
    """The checklist CSV is missing, empty or has the wrong columns."""


def load_rows(path):
    p = Path(path)
    if not p.is_file():
        raise CsvError("checklist CSV not found: %s" % p)
    try:
        text = p.read_text(encoding="utf-8")
    except OSError as exc:
        raise CsvError("cannot read %s: %r" % (p, exc))
    reader = csv.DictReader(text.splitlines())
    fields = reader.fieldnames or []
    missing = [c for c in COLUMNS if c not in fields]
    if missing:
        raise CsvError("checklist CSV missing column(s): %s" % ", ".join(missing))
    extra = [c for c in fields if c and c not in COLUMNS]
    if extra:
        raise CsvError("checklist CSV has unexpected column(s): %s" % ", ".join(extra))
    rows = [dict(row) for row in reader]
    if not rows:
        raise CsvError("checklist CSV has a header but no rows")
    return rows


def cell(row, name):
    return (row.get(name) or "").strip()


def validate_rows(rows):
    """Return human-readable violations; an empty list means the rows are usable."""
    problems = []
    for i, row in enumerate(rows, 1):
        where = "row %d" % i
        for col in ("observed", "expected"):
            label = cell(row, col + "_label")
            value = cell(row, col)
            spot = "%s (%s)" % (where, col)
            if label not in ALLOWED_LABELS:
                problems.append("%s: label %r must be FACT or UNKNOWN" % (spot, label or "(empty)"))
                continue
            if label == "FACT" and not value:
                problems.append("%s: FACT needs a value" % spot)
            if label == "UNKNOWN" and value:
                problems.append("%s: UNKNOWN must be empty, got %r (never 0 or safe)" % (spot, value))
        if not cell(row, "source").startswith("http"):
            problems.append("%s: source is not a URL: %r" % (where, cell(row, "source")))
    return problems


def unknown_wording(row, obs, obs_label, exp, exp_label):
    if obs_label == "UNKNOWN" and obs:
        return obs
    if exp_label == "UNKNOWN" and exp:
        return exp
    return cell(row, "notes") or "not captured in the source"


def render_card(rows):
    """Return the dataset card body as a Markdown string."""
    facts = []
    unknowns = []
    for row in rows:
        step = cell(row, "step_no")
        action = cell(row, "action").rstrip(".")
        obs, obs_label = cell(row, "observed"), cell(row, "observed_label")
        exp, exp_label = cell(row, "expected"), cell(row, "expected_label")
        prefix = "%s. %s" % (step, action) if step else action
        if obs_label == "FACT" and exp_label == "FACT":
            facts.append("- **%s** \u2014 observed: %s; expected: %s" % (prefix, obs, exp))
        elif obs_label == "UNKNOWN" or exp_label == "UNKNOWN":
            unknowns.append("- **%s** \u2014 not captured in the source: %s" % (prefix, unknown_wording(row, obs, obs_label, exp, exp_label)))
        else:
            facts.append("- **%s** \u2014 observed: %s (%s); expected: %s (%s)" % (prefix, obs or "null", obs_label, exp or "null", exp_label))

    lines = [
        "# " + TITLE,
        "",
        "Labelled FACT/UNKNOWN reproduction checklist for the MCP window-disappearance",
        "bug in Open Design 0.27.1 on Windows. The bug was **not** reproduced by the",
        "compiler; nothing here is an independent confirmation.",
        "",
        "Issue: " + ISSUE_URL,
        "Related issues named in the sources: " + " and ".join(RELATED),
        "",
        "## Columns",
        "",
        "step_no, action, observed, observed_label, expected, expected_label, notes, source",
        "",
        "## FACT",
        "",
    ]
    lines.extend(facts or ["- (none recorded)"])
    lines.extend(["", "## UNKNOWN (still uncaptured)", ""])
    lines.extend(unknowns or ["- (none recorded)"])
    lines.extend(
        [
            "",
            "## What could not be checked",
            "",
            "The bug was not reproduced on Windows; no exit code, daemon logs or",
            "died-vs-hidden evidence exist in the sources; whether " + RELATED[0] + " or " + RELATED[1],
            "share this cause is unstated; behaviour after 0.27.1 is unstated.",
            "",
        ]
    )
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Render the opendesign-9552 checklist card body.")
    parser.add_argument("--csv", default=str(DEFAULT_CSV), help="checklist CSV path")
    args = parser.parse_args(argv)
    try:
        rows = load_rows(args.csv)
    except CsvError as exc:
        print("FAIL " + str(exc))
        print("EXIT=2")
        return 2
    problems = validate_rows(rows)
    if problems:
        for problem in problems:
            print("FAIL " + problem)
        print("EXIT=1")
        return 1
    print(render_card(rows))
    print("EXIT=0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
