#!/usr/bin/env python3
"""Standalone self-test for opendesign-9552-repro-checklist verification.

Run from this folder with no arguments and no network:
  python3 self_test.py; echo EXIT=$?

It exercises the checklist validation logic below on embedded sample rows
(FACT/UNKNOWN rules, sequential step numbers, source URL) and verifies
ARTIFACTS.md in this folder carries the recorded host result. It writes no
run log; HivemindOS writes each run into SELFTEST_OUTPUT.md.
"""
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
ISSUE = "https://github.com/nexu-io/open-design/issues/9552"
DATASET = "https://huggingface.co/datasets/hivepunk-632-4934c76e/opendesign-9552-repro-checklist"
LABELS = ("FACT", "UNKNOWN")

GOOD = [
    {"step_no": "1", "action": "open the issue", "value": "issue 9552 exists", "label": "FACT", "source": ISSUE},
    {"step_no": "2", "action": "check exit code", "value": "", "label": "UNKNOWN", "source": ISSUE},
    {"step_no": "3", "action": "check daemon logs", "value": "logs not available", "label": "FACT", "source": ISSUE},
]


def verify(rows):
    problems = []
    if not rows:
        return ["no rows"]
    seen = []
    for i, row in enumerate(rows, 1):
        try:
            n = int(row.get("step_no", ""))
        except Exception:
            problems.append("row %d: step_no not an integer" % i)
            continue
        seen.append(n)
        label = row.get("label", "")
        value = (row.get("value") or "").strip()
        source = (row.get("source") or "").strip()
        if label not in LABELS:
            problems.append("row %d: label %r is not FACT/UNKNOWN" % (i, label))
        if label == "FACT" and not value:
            problems.append("row %d: FACT needs a value" % i)
        if label == "UNKNOWN" and value:
            problems.append("row %d: UNKNOWN must be empty, got %r" % (i, value))
        if source != ISSUE:
            problems.append("row %d: source is not the issue URL" % i)
    if seen != list(range(1, len(rows) + 1)):
        problems.append("step_no values are not sequential 1..n: %r" % seen)
    if len(seen) != len(set(seen)):
        problems.append("duplicate step_no values")
    return problems


def copy(rows):
    return [dict(r) for r in rows]


def artifacts():
    return (BASE / "ARTIFACTS.md").read_text(encoding="utf-8")


PASSED = []
FAILED = []


def check(name, fn):
    try:
        fn()
        PASSED.append(name)
    except Exception as exc:
        FAILED.append("%s (%r)" % (name, exc))


def expect(cond, msg):
    if not cond:
        raise AssertionError(msg)


def rejected(rows):
    expect(verify(rows), "verify accepted bad rows")


def main():
    def good_passes():
        expect(verify(copy(GOOD)) == [], verify(copy(GOOD)))

    def nonsequential():
        r = copy(GOOD); r[1]["step_no"] = "5"; rejected(r)

    def fact_empty():
        r = copy(GOOD); r[0]["value"] = ""; rejected(r)

    def unknown_value():
        r = copy(GOOD); r[1]["value"] = "no exit code recorded"; rejected(r)

    def unknown_zero():
        r = copy(GOOD); r[1]["value"] = "0"; rejected(r)

    def unknown_safe():
        r = copy(GOOD); r[1]["value"] = "safe"; rejected(r)

    def derived_label():
        r = copy(GOOD); r[0]["label"] = "DERIVED"; rejected(r)

    def lowercase_label():
        r = copy(GOOD); r[0]["label"] = "fact"; rejected(r)

    def wrong_source():
        r = copy(GOOD); r[0]["source"] = "https://example.invalid/x"; rejected(r)

    def fact_spaces():
        r = copy(GOOD); r[0]["value"] = "   "; rejected(r)

    def missing_step():
        r = copy(GOOD); r[0]["step_no"] = ""; rejected(r)

    def noninteger_step():
        r = copy(GOOD); r[0]["step_no"] = "x"; rejected(r)

    def empty_rows():
        rejected([])

    def duplicate_step():
        r = copy(GOOD); r[1]["step_no"] = "1"; rejected(r)

    def art_count():
        expect("22 check(s), 0 failed" in artifacts(), artifacts()[:200])

    def art_zero_failed():
        expect("0 failed" in artifacts(), "0 failed missing")

    def art_run():
        expect("46388482545" in artifacts(), "run id missing")

    def art_date():
        expect("2026-11-30 09:13 UTC" in artifacts(), "date missing")

    def art_unchanged():
        expect("data/checklist.csv is unchanged" in artifacts(), "unchanged statement missing")

    def art_dataset():
        expect(DATASET in artifacts(), "dataset url missing")

    def art_issue():
        expect(ISSUE in artifacts(), "issue url missing")

    def art_ready():
        expect("ready for Hugging Face publishing" in artifacts(), "ready statement missing")

    tests = (
        ("good sample rows pass", good_passes),
        ("non-sequential step_no rejected", nonsequential),
        ("FACT with empty value rejected", fact_empty),
        ("UNKNOWN with a value rejected", unknown_value),
        ("UNKNOWN stored as 0 rejected", unknown_zero),
        ("UNKNOWN stored as safe rejected", unknown_safe),
        ("DERIVED label rejected", derived_label),
        ("lower-case fact label rejected", lowercase_label),
        ("row without issue source rejected", wrong_source),
        ("FACT with blank value rejected", fact_spaces),
        ("missing step_no rejected", missing_step),
        ("non-integer step_no rejected", noninteger_step),
        ("empty row set rejected", empty_rows),
        ("duplicate step_no rejected", duplicate_step),
        ("ARTIFACTS records 22 checks 0 failed", art_count),
        ("ARTIFACTS records 0 failed", art_zero_failed),
        ("ARTIFACTS records host run id", art_run),
        ("ARTIFACTS records ran-at date", art_date),
        ("ARTIFACTS states checklist.csv unchanged", art_unchanged),
        ("ARTIFACTS records dataset URL", art_dataset),
        ("ARTIFACTS records issue URL", art_issue),
        ("ARTIFACTS states ready for publishing", art_ready),
    )
    for name, fn in tests:
        check(name, fn)
    for name in PASSED:
        print("PASS " + name)
    for name in FAILED:
        print("FAIL " + name)
    print("self_test: %d check(s), %d failed" % (len(PASSED) + len(FAILED), len(FAILED)))
    print("EXIT=%d" % (0 if not FAILED else 1))
    return 0 if not FAILED else 1


if __name__ == "__main__":
    sys.exit(main())
