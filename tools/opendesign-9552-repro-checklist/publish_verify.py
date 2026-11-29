#!/usr/bin/env python3
"""Publish-readiness check for opendesign-9552-repro-checklist. Offline only.

Run from this folder with no arguments and no network:
  python3 publish_verify.py; echo EXIT=$?

It checks data/checklist.csv and README.md exactly as committed: 13 rows,
labels exactly FACT or UNKNOWN, UNKNOWN cells empty, every row citing the
source issue, and the six caveats present in README.md. It prints the two
files a publish play should upload. It publishes nothing.

Untested: this script is not exercised by self_test.py; its own run has not
been confirmed by the step that added it.
"""
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))

import checklist_rows

README_PATH = BASE / "README.md"
CSV_PATH = BASE / "data" / "checklist.csv"
DATASET_URL = "https://huggingface.co/datasets/hivepunk-632-4934c76e/opendesign-9552-windows-mcp-repro-checklist"
ACCOUNT = "hivepunk-632-4934c76e"
EARLIER_URL = "https://huggingface.co/datasets/hivepunk-632-4934c76e/opendesign-windows-mcp-disappearance-bug-facts"
CAVEATS = (
    "not** reproduced on Windows",
    "exit code** is not recorded",
    "**Daemon logs** were not available",
    "**died or was only hidden** is not stated",
    "**#9237** and **#7154** share this cause is not stated",
    "**after 0.27.1** is not stated",
)
UPLOAD = ("README.md", "data/checklist.csv")


def check_all():
    problems = []
    rows = checklist_rows.load_rows(CSV_PATH)
    if len(rows) != 13:
        problems.append("expected 13 rows, got %d" % len(rows))
    problems.extend(checklist_rows.validate_rows(rows))
    steps = [checklist_rows.cell(r, "step_no") for r in rows]
    if steps != [str(i) for i in range(1, 14)]:
        problems.append("step_no not 1..13: %r" % steps)
    text = README_PATH.read_text(encoding="utf-8")
    for caveat in CAVEATS:
        if caveat not in text:
            problems.append("README.md missing caveat: %s" % caveat)
    for needle in (DATASET_URL, ACCOUNT, EARLIER_URL, checklist_rows.ISSUE_URL):
        if needle not in text:
            problems.append("README.md missing: %s" % needle)
    return problems


def main():
    problems = check_all()
    if problems:
        for p in problems:
            print("FAIL " + p)
        print("EXIT=1")
        return 1
    print("PASS checklist.csv: 13 rows, FACT/UNKNOWN, UNKNOWN empty")
    print("PASS README.md: six caveats, account, own dataset URL, earlier dataset noted")
    print("UPLOAD " + " ".join(UPLOAD))
    print("EXIT=0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
