#!/usr/bin/env python3
"""Self-test for opendesign-9552-repro-checklist. Run alone, no arguments, no network.

This imports and runs the folder's own tool (checklist_rows.py) on its real
sample data (data/checklist.csv), compares what comes out with what should,
and also feeds mutated rows back through checklist_rows.validate_rows().
Exit 0 only when every check passes. HivemindOS writes each host run into
SELFTEST_OUTPUT.md; this file writes no run log.
"""
import copy
import csv
import io
import sys
import tempfile
from contextlib import redirect_stdout
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))

import checklist_rows  # noqa: E402  the tool under test, in this folder

ISSUE = checklist_rows.ISSUE_URL
DATASET = "https://huggingface.co/datasets/hivepunk-632-4934c76e/opendesign-9552-repro-checklist"
CSV_PATH = BASE / "data" / "checklist.csv"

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


def rows():
    return checklist_rows.load_rows(CSV_PATH)


def expect_rejected(mutator):
    data = copy.deepcopy(rows())
    mutator(data)
    problems = checklist_rows.validate_rows(data)
    expect(problems, "validate_rows accepted mutated rows")


def write_csv(tmp, fieldnames, data_rows):
    path = Path(tmp) / "bad.csv"
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(data_rows)
    return path


def main():
    def real_csv_loads_13():
        loaded = rows()
        expect(len(loaded) == 13, "expected 13 rows, got %d" % len(loaded))

    def real_csv_validates_clean():
        problems = checklist_rows.validate_rows(rows())
        expect(problems == [], problems)

    def step_numbers_sequential():
        steps = [checklist_rows.cell(r, "step_no") for r in rows()]
        expect(steps == [str(i) for i in range(1, 14)], steps)

    def every_row_cites_issue():
        for r in rows():
            expect(checklist_rows.cell(r, "source") == ISSUE, r)

    def label_counts_match_card():
        data = rows()
        labels = []
        for r in data:
            labels.append(checklist_rows.cell(r, "observed_label"))
            labels.append(checklist_rows.cell(r, "expected_label"))
        expect(labels.count("FACT") == 18, labels.count("FACT"))
        expect(labels.count("UNKNOWN") == 8, labels.count("UNKNOWN"))
        unknown_rows = [r for r in data if "UNKNOWN" in (checklist_rows.cell(r, "observed_label"), checklist_rows.cell(r, "expected_label"))]
        expect(len(unknown_rows) == 5, len(unknown_rows))

    def render_contains_sections_and_sources():
        card = checklist_rows.render_card(rows())
        for needle in ("# " + checklist_rows.TITLE, ISSUE, "## FACT", "## UNKNOWN", "## What could not be checked"):
            expect(needle in card, "rendered card missing %r" % needle)

    def render_keeps_unknown_wording():
        card = checklist_rows.render_card(rows())
        expect("#9237" in card and "#7154" in card, "related issues missing from render")
        expect("exit code" in card.lower(), "exit-code wording missing from render")

    def main_on_real_csv_exits_0():
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = checklist_rows.main([])
        out = buf.getvalue()
        expect(code == 0, "main() returned %r" % code)
        expect("EXIT=0" in out and checklist_rows.TITLE in out, out[-200:])

    def fact_empty_rejected():
        expect_rejected(lambda d: d[0].__setitem__("observed", ""))

    def unknown_with_value_rejected():
        expect_rejected(lambda d: d[1].__setitem__("observed", "no configuration recorded"))

    def unknown_zero_rejected():
        expect_rejected(lambda d: d[10].__setitem__("observed", "0"))

    def bad_label_rejected():
        expect_rejected(lambda d: d[0].__setitem__("observed_label", "DERIVED"))

    def wrong_source_rejected():
        expect_rejected(lambda d: d[0].__setitem__("source", "https://example.invalid/x"))

    def no_issue_source_rejected():
        expect_rejected(lambda d: d[0].__setitem__("source", ""))

    def missing_file_raises_csv_error():
        try:
            checklist_rows.load_rows(BASE / "data" / "nope.csv")
        except checklist_rows.CsvError:
            return
        raise AssertionError("load_rows accepted a missing file")

    def missing_column_raises_csv_error():
        with tempfile.TemporaryDirectory() as tmp:
            path = write_csv(tmp, ["step_no", "action"], [{"step_no": "1", "action": "x"}])
            try:
                checklist_rows.load_rows(path)
            except checklist_rows.CsvError:
                return
        raise AssertionError("load_rows accepted a CSV with missing columns")

    def main_on_bad_csv_exits_1():
        with tempfile.TemporaryDirectory() as tmp:
            good = rows()[0]
            bad = dict(good)
            bad["observed"] = ""
            path = write_csv(tmp, list(checklist_rows.COLUMNS), [bad])
            buf = io.StringIO()
            with redirect_stdout(buf):
                code = checklist_rows.main(["--csv", str(path)])
        expect(code == 1, "main() on bad CSV returned %r" % code)
        expect("EXIT=1" in buf.getvalue(), buf.getvalue()[-200:])

    def artifacts_records_design():
        text = (BASE / "ARTIFACTS.md").read_text(encoding="utf-8")
        expect("23 check(s)" in text, text[:200])
        expect("data/checklist.csv is unchanged" in text, "unchanged statement missing")

    def artifacts_records_urls():
        text = (BASE / "ARTIFACTS.md").read_text(encoding="utf-8")
        expect(DATASET in text, "dataset URL missing")
        expect(ISSUE in text, "issue URL missing")
        expect("SELFTEST_OUTPUT.md" in text, "host output note missing")

    def render_comment_labels_and_unknowns():
        text = checklist_rows.render_comment(rows())
        expect(ISSUE in text, "comment missing issue URL")
        for step in range(1, 14):
            expect("| %d |" % step in text, "comment missing step %d" % step)
        expect(text.count("FACT") >= 18, "FACT labels missing")
        expect(text.count("UNKNOWN") >= 8, "UNKNOWN labels missing")
        expect("## UNKNOWN items (plain list)" in text, "plain UNKNOWN list missing")
        for needle in ("step 2 observed", "step 9 expected", "step 11", "step 12", "step 13", "#9237", "#7154"):
            expect(needle in text, "comment missing %r" % needle)

    def comment_body_matches_render():
        text = (BASE / "comment_body.md").read_text(encoding="utf-8")
        expect(text == checklist_rows.render_comment(rows()), "comment_body.md differs from render_comment()")

    def comment_body_image_alt_and_format():
        text = (BASE / "comment_body.md").read_text(encoding="utf-8")
        expect(checklist_rows.IMAGE_FILE in text, "explainer image file not referenced")
        expect(checklist_rows.IMAGE_ALT in text, "alt text missing")
        expect("Alt text:" in text, "Alt text label missing")
        expect("is a JPEG, not a PNG" in text, "JPEG-not-PNG note missing")
        expect("$0.0032" in text, "image cost missing")

    def artifacts_records_image_cost_and_format():
        text = (BASE / "ARTIFACTS.md").read_text(encoding="utf-8")
        expect("$0.0032" in text, "image cost missing from ARTIFACTS")
        expect("not a PNG" in text, "JPEG-not-PNG note missing from ARTIFACTS")
        expect("explainer.jpeg" in text, "explainer file missing from ARTIFACTS")
        expect(checklist_rows.IMAGE_ALT in text, "alt text missing from ARTIFACTS")

    tests = (
        ("tool loads real checklist.csv with 13 rows", real_csv_loads_13),
        ("tool validates real rows clean", real_csv_validates_clean),
        ("real step_no values are 1..13", step_numbers_sequential),
        ("every real row cites the source issue", every_row_cites_issue),
        ("real FACT/UNKNOWN cell and row counts match", label_counts_match_card),
        ("render_card contains sections and issue URL", render_contains_sections_and_sources),
        ("render_card keeps UNKNOWN wording and related issues", render_keeps_unknown_wording),
        ("tool main() on real CSV exits 0", main_on_real_csv_exits_0),
        ("FACT with empty value rejected by tool", fact_empty_rejected),
        ("UNKNOWN with a value rejected by tool", unknown_with_value_rejected),
        ("UNKNOWN stored as 0 rejected by tool", unknown_zero_rejected),
        ("DERIVED label rejected by tool", bad_label_rejected),
        ("row without issue source rejected by tool", wrong_source_rejected),
        ("row with no issue source (empty) rejected by tool", no_issue_source_rejected),
        ("load_rows missing file raises CsvError", missing_file_raises_csv_error),
        ("load_rows missing column raises CsvError", missing_column_raises_csv_error),
        ("tool main() on bad CSV exits 1", main_on_bad_csv_exits_1),
        ("ARTIFACTS records 23-check design and unchanged data", artifacts_records_design),
        ("ARTIFACTS records dataset, issue and host output note", artifacts_records_urls),
        ("render_comment has FACT/UNKNOWN labels, issue URL and plain UNKNOWN list", render_comment_labels_and_unknowns),
        ("comment_body.md matches render_comment() output", comment_body_matches_render),
        ("comment_body.md has explainer alt text and JPEG-not-PNG note", comment_body_image_alt_and_format),
        ("ARTIFACTS records image cost, format and alt text", artifacts_records_image_cost_and_format),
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
