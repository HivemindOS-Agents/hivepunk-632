#!/usr/bin/env python3
"""Folder-local self-test for hf-dataset-card-check.

Run from this folder with no arguments and no network:
  python3 self_test.py; echo EXIT=$?

It imports card_check and runs it on the sample card and data CSV committed
next to it, plus deliberately broken copies it writes to a temp dir, and exits
0 only when every check passes. It writes no run log; HivemindOS writes each
run into SELFTEST_OUTPUT.md. It does not run fetch_card.py (network).
"""
import contextlib
import csv
import io
import sys
import tempfile
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))

import card_check

GOOD_CARD = BASE / "sample" / "README.md"
GOOD_CSV = BASE / "sample" / "checklist.csv"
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


def run(card, data=None):
    argv = ["--card", str(card)]
    if data is not None:
        argv += ["--csv", str(data)]
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = card_check.main(argv)
    return code, buf.getvalue()


def write(text, suffix=".md"):
    tmp = tempfile.NamedTemporaryFile("w", suffix=suffix, delete=False, encoding="utf-8")
    tmp.write(text)
    tmp.close()
    return Path(tmp.name)


def main():
    def sample_passes():
        code, out = run(GOOD_CARD, GOOD_CSV)
        expect(code == 0, "expected 0, got %d\n%s" % (code, out))
        expect("EXIT=0" in out, out)
        expect("0 problem(s)" in out, out)

    def missing_card_exits_two():
        code, out = run(BASE / "nope.md")
        expect(code == 2, "expected 2, got %d" % code)
        expect("EXIT=2" in out, out)

    def missing_front_matter_flagged():
        p = write("# Title\n\n## Files\n## How to use\n## Caveats\n## Untested\n")
        code, out = run(p)
        expect(code == 1, "expected 1, got %d" % code)
        expect("no YAML front matter" in out, out)

    def unclosed_front_matter_flagged():
        p = write("---\nlicense: cc0-1.0\n\n# Title\n")
        code, out = run(p)
        expect(code == 1, "expected 1, got %d" % code)
        expect("never closed" in out, out)

    def missing_license_flagged():
        text = GOOD_CARD.read_text(encoding="utf-8").replace("license: cc0-1.0\n", "")
        code, out = run(write(text))
        expect(code == 1, "expected 1, got %d" % code)
        expect("no license: field" in out, out)

    def empty_license_flagged():
        text = GOOD_CARD.read_text(encoding="utf-8").replace("license: cc0-1.0", "license:")
        code, out = run(write(text))
        expect(code == 1, "expected 1, got %d" % code)
        expect("license: is present but empty" in out, out)

    def missing_section_flagged():
        text = GOOD_CARD.read_text(encoding="utf-8").replace("## Caveats", "## Notes")
        code, out = run(write(text))
        expect(code == 1, "expected 1, got %d" % code)
        expect("missing section heading: Caveats" in out, out)

    def missing_required_url_flagged():
        text = GOOD_CARD.read_text(encoding="utf-8").replace(card_check.REQUIRED_URLS[1], "https://example.invalid/none")
        code, out = run(write(text))
        expect(code == 1, "expected 1, got %d" % code)
        expect("missing required URL" in out, out)

    def missing_earlier_url_flagged():
        text = GOOD_CARD.read_text(encoding="utf-8").replace(card_check.EARLIER_URL, "https://example.invalid/old")
        code, out = run(write(text))
        expect(code == 1, "expected 1, got %d" % code)
        expect("earlier dataset URL not mentioned" in out, out)

    def empty_link_flagged():
        text = GOOD_CARD.read_text(encoding="utf-8") + "\nSee [here]() for more.\n"
        code, out = run(write(text))
        expect(code == 1, "expected 1, got %d" % code)
        expect("markdown link with an empty target" in out, out)

    def no_title_flagged():
        text = GOOD_CARD.read_text(encoding="utf-8").replace("# OpenDesign 9552 Windows MCP repro checklist", "#### Small title")
        code, out = run(write(text))
        expect(code == 1, "expected 1, got %d" % code)
        expect("no level-1 title" in out, out)

    def csv_missing_source_flagged():
        tmp = tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, encoding="utf-8")
        tmp.write("step_no,action\n1,do a thing\n")
        tmp.close()
        code, out = run(GOOD_CARD, Path(tmp.name))
        expect(code == 1, "expected 1, got %d" % code)
        expect("no source column" in out, out)

    def csv_row_without_url_flagged():
        rows = list(csv.DictReader(GOOD_CSV.read_text(encoding="utf-8").splitlines()))
        rows[0]["source"] = "not-a-url"
        buf = io.StringIO()
        w = csv.DictWriter(buf, fieldnames=list(rows[0].keys()))
        w.writeheader()
        for r in rows:
            w.writerow(r)
        code, out = run(GOOD_CARD, write(buf.getvalue(), ".csv"))
        expect(code == 1, "expected 1, got %d" % code)
        expect("row source is not a URL" in out, out)

    def csv_empty_flagged():
        code, out = run(GOOD_CARD, write("step_no,source\n", ".csv"))
        expect(code == 1, "expected 1, got %d" % code)
        expect("csv: no data rows" in out, out)

    tests = (
        ("sample card and CSV pass with exit 0", sample_passes),
        ("missing card file exits 2", missing_card_exits_two),
        ("card without front matter is flagged", missing_front_matter_flagged),
        ("unclosed front matter is flagged", unclosed_front_matter_flagged),
        ("card without a license field is flagged", missing_license_flagged),
        ("empty license value is flagged", empty_license_flagged),
        ("missing Caveats section is flagged", missing_section_flagged),
        ("missing required dataset URL is flagged", missing_required_url_flagged),
        ("missing earlier dataset URL is flagged", missing_earlier_url_flagged),
        ("empty markdown link is flagged", empty_link_flagged),
        ("card without a level-1 title is flagged", no_title_flagged),
        ("CSV without a source column is flagged", csv_missing_source_flagged),
        ("CSV row whose source is not a URL is flagged", csv_row_without_url_flagged),
        ("CSV with no data rows is flagged", csv_empty_flagged),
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
