#!/usr/bin/env python3
"""Folder-local self-test for opendesign-9552-repro-checklist.

Run from this folder with no arguments and no network:
  python3 self_test.py; echo EXIT=$?

It imports checklist_rows, parses the committed data/checklist.csv, renders it,
and checks README.md, ARTIFACTS.md and READY_TO_POST.md, and exits 0 only when
every check passes. It writes no run log; HivemindOS writes each run into
SELFTEST_OUTPUT.md.
"""
import csv
import io
import sys
import tempfile
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))

import checklist_rows

CSV_PATH = BASE / "data" / "checklist.csv"
README_PATH = BASE / "README.md"
ARTIFACTS_PATH = BASE / "ARTIFACTS.md"
POST_PATH = BASE / "READY_TO_POST.md"
CHECKLIST_URL = "https://huggingface.co/datasets/hivepunk-632-4934c76e/opendesign-9552-repro-checklist"
EARLIER_URL = "https://huggingface.co/datasets/hivepunk-632-4934c76e/opendesign-windows-mcp-disappearance-bug-facts"
PASSED = []
FAILED = []
FIELDS = list(checklist_rows.COLUMNS)


def check(name, fn):
    try:
        fn()
        PASSED.append(name)
    except Exception as exc:
        FAILED.append("%s (%r)" % (name, exc))


def expect(condition, message):
    if not condition:
        raise AssertionError(message)


def base_rows():
    return [dict(r) for r in checklist_rows.load_rows(CSV_PATH)]


def write_csv(rows):
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=FIELDS)
    writer.writeheader()
    for row in rows:
        writer.writerow(row)
    tmp = tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, encoding="utf-8")
    tmp.write(buf.getvalue())
    tmp.close()
    return Path(tmp.name)


def main():
    def loads_and_validates():
        rows = checklist_rows.load_rows(CSV_PATH)
        expect(len(rows) == 13, "expected 13 rows, got %d" % len(rows))
        expect(checklist_rows.validate_rows(rows) == [], checklist_rows.validate_rows(rows))

    def column_set_exact():
        header = CSV_PATH.read_text(encoding="utf-8").splitlines()[0]
        got = [c.strip() for c in header.split(",")]
        expect(got == FIELDS, "header mismatch: %r" % got)

    def step_numbers_in_order():
        got = [checklist_rows.cell(r, "step_no") for r in base_rows()]
        expect(got == [str(i) for i in range(1, 14)], "step_no: %r" % got)

    def commas_survive_parsing():
        rows = checklist_rows.load_rows(CSV_PATH)
        for i, row in enumerate(rows, 1):
            expect(None not in row, "row %d has an extra field from an unquoted comma" % i)
        joined = " ".join(checklist_rows.cell(r, "observed") + " " + checklist_rows.cell(r, "expected") for r in rows)
        expect("connection initialization, not during tool execution" in joined, "quoted cell split")

    def facts_have_values():
        rows = base_rows()
        for i, row in enumerate(rows, 1):
            for col in ("observed", "expected"):
                if checklist_rows.cell(row, col + "_label") == "FACT":
                    expect(checklist_rows.cell(row, col) != "", "row %d %s FACT empty" % (i, col))

    def unknowns_are_empty():
        rows = base_rows()
        for i, row in enumerate(rows, 1):
            for col in ("observed", "expected"):
                if checklist_rows.cell(row, col + "_label") == "UNKNOWN":
                    v = checklist_rows.cell(row, col)
                    expect(v == "", "row %d %s UNKNOWN carries %r" % (i, col, v))

    def unknown_wording_lives_in_notes():
        rows = base_rows()
        for i, row in enumerate(rows, 1):
            labels = [checklist_rows.cell(row, "observed_label"), checklist_rows.cell(row, "expected_label")]
            if "UNKNOWN" in labels:
                expect(checklist_rows.cell(row, "notes") != "", "row %d UNKNOWN without a note" % i)

    def labels_uppercase_only():
        rows = base_rows()
        rows[0]["observed_label"] = "fact"
        problems = checklist_rows.validate_rows(rows)
        expect(any("must be FACT or UNKNOWN" in p for p in problems), problems)

    def fact_without_value_rejected():
        rows = base_rows()
        rows[0]["observed"] = ""
        problems = checklist_rows.validate_rows(rows)
        expect(any("FACT needs a value" in p for p in problems), problems)

    def unknown_with_value_rejected():
        rows = base_rows()
        rows[10]["observed"] = "0"
        problems = checklist_rows.validate_rows(rows)
        expect(any("UNKNOWN must be empty" in p for p in problems), problems)

    def unknown_as_safe_rejected():
        rows = base_rows()
        rows[11]["expected"] = "safe"
        problems = checklist_rows.validate_rows(rows)
        expect(any("UNKNOWN must be empty" in p for p in problems), problems)

    def missing_source_rejected():
        rows = base_rows()
        rows[3]["source"] = ""
        problems = checklist_rows.validate_rows(rows)
        expect(any("source is not a URL" in p for p in problems), problems)

    def every_row_has_issue_source():
        for i, row in enumerate(base_rows(), 1):
            expect(checklist_rows.cell(row, "source") == checklist_rows.ISSUE_URL, "row %d source" % i)

    def missing_csv_exits_two():
        import contextlib
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = checklist_rows.main(["--csv", str(BASE / "nope.csv")])
        expect(code == 2, "expected 2, got %d" % code)
        expect("EXIT=2" in buf.getvalue(), buf.getvalue())

    def header_only_exits_two():
        import contextlib
        path = write_csv([])
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = checklist_rows.main(["--csv", str(path)])
        expect(code == 2, "expected 2, got %d" % code)

    def extra_column_exits_two():
        import contextlib
        tmp = tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, encoding="utf-8")
        tmp.write(",".join(FIELDS) + ",junk\n" + ",".join(["1"] + ["x"] * len(FIELDS)) + ",z\n")
        tmp.close()
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = checklist_rows.main(["--csv", tmp.name])
        expect(code == 2, "expected 2, got %d" % code)

    def main_exits_zero_and_prints_sections():
        import contextlib
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            code = checklist_rows.main(["--csv", str(CSV_PATH)])
        out = buf.getvalue()
        expect(code == 0, "expected 0, got %d" % code)
        expect("EXIT=0" in out, out[-80:])
        expect("## FACT" in out and "## UNKNOWN" in out, "sections missing")

    def card_mentions_title_columns_and_steps():
        text = checklist_rows.render_card(base_rows())
        expect(text.startswith("# " + checklist_rows.TITLE), text[:60])
        for name in checklist_rows.COLUMNS:
            expect(name in text, "column %s not in card" % name)
        for step in ("1.", "5.", "10.", "13."):
            expect("**%s" % step in text, "step %s not rendered" % step)

    def card_mentions_related_and_caveats():
        text = checklist_rows.render_card(base_rows())
        for rel in checklist_rows.RELATED:
            expect(rel in text, "%s not in card" % rel)
        expect("not reproduced" in text.lower(), "no not-reproduced caveat")
        expect("exit code" in text.lower(), "no exit-code caveat")
        expect("daemon" in text.lower(), "no daemon-log caveat")
        expect("0.27.1" in text, "no version caveat")

    def card_marks_no_active_bug_reproduced():
        rows = base_rows()
        expect(all(checklist_rows.cell(r, "observed_label") in checklist_rows.ALLOWED_LABELS for r in rows), "bad label")
        expect(all(checklist_rows.cell(r, "expected_label") in checklist_rows.ALLOWED_LABELS for r in rows), "bad label")

    def ready_to_post_exists_and_has_the_text():
        text = POST_PATH.read_text(encoding="utf-8")
        expect("https://github.com/nexu-io/open-design/issues/9552" in text, "no target issue")
        expect(CHECKLIST_URL in text, "comment does not cite the checklist dataset URL")
        expect("13 rows" in text, "no row count")
        expect("11 FACT rows" in text and "5 UNKNOWN cells" in text, "no FACT/UNKNOWN counts")
        expect("#9237" in text and "#7154" in text, "related issues missing")
        expect("not reproduced" in text.lower(), "no not-reproduced caveat")

    def ready_to_post_does_not_claim_a_post():
        text = POST_PATH.read_text(encoding="utf-8")
        expect("comment_url: (unset)" in text, "comment_url must stay unset until a real post")
        expect("not posted" in text.lower(), "no not-posted line")
        expect("http" not in text.split("comment_url:")[1].split("\n")[0], "comment_url must not hold a URL")

    def readme_cites_checklist_url_and_counts():
        text = README_PATH.read_text(encoding="utf-8")
        expect(CHECKLIST_URL in text, "README missing the checklist dataset URL")
        expect(EARLIER_URL in text, "README should still note the earlier dataset")
        expect("11 FACT rows and 5 UNKNOWN cells" in text, "README missing the counts")
        for caveat in ("not** reproduced on Windows", "exit code** is not recorded",
                       "**Daemon logs** were not available", "**died or was only hidden** is not stated",
                       "**#9237** and **#7154** share this cause is not stated", "**after 0.27.1** is not stated"):
            expect(caveat in text, "README missing caveat: %s" % caveat)

    def artifacts_logs_unset_comment_url():
        text = ARTIFACTS_PATH.read_text(encoding="utf-8")
        expect("issues/9552" in text, "ARTIFACTS missing the target issue")
        expect("comment_url: (unset)" in text, "ARTIFACTS must record an unset comment_url")
        expect("no comment URL to record" in text or "unset" in text, "ARTIFACTS missing the reason")

    tests = (
        ("committed CSV loads 13 rows and passes the labelling rule", loads_and_validates),
        ("CSV header is exactly the documented column set", column_set_exact),
        ("step_no runs 1..13 in order", step_numbers_in_order),
        ("cells containing commas survive csv parsing", commas_survive_parsing),
        ("every FACT cell has a value", facts_have_values),
        ("every UNKNOWN cell is empty", unknowns_are_empty),
        ("every UNKNOWN row carries its wording in notes", unknown_wording_lives_in_notes),
        ("lower-case fact label is rejected", labels_uppercase_only),
        ("FACT with an empty value is rejected", fact_without_value_rejected),
        ("UNKNOWN carrying 0 is rejected", unknown_with_value_rejected),
        ("UNKNOWN carrying 'safe' is rejected", unknown_as_safe_rejected),
        ("row without a source URL is rejected", missing_source_rejected),
        ("every row cites the issue URL", every_row_has_issue_source),
        ("missing CSV exits 2", missing_csv_exits_two),
        ("CSV with no rows exits 2", header_only_exits_two),
        ("CSV with an unexpected column exits 2", extra_column_exits_two),
        ("main() prints FACT/UNKNOWN and exits 0", main_exits_zero_and_prints_sections),
        ("card body names the title, every column and steps 1/5/10/13", card_mentions_title_columns_and_steps),
        ("card body names the related issues and the caveats", card_mentions_related_and_caveats),
        ("all labels are exactly FACT or UNKNOWN", card_marks_no_active_bug_reproduced),
        ("ready-to-post comment cites the target issue, dataset URL and counts", ready_to_post_exists_and_has_the_text),
        ("ready-to-post comment claims no post and leaves comment_url unset", ready_to_post_does_not_claim_a_post),
        ("README cites the checklist URL, the counts and all six caveats", readme_cites_checklist_url_and_counts),
        ("ARTIFACTS records the target issue and an unset comment_url", artifacts_logs_unset_comment_url),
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
