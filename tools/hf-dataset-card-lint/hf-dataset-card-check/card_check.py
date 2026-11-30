#!/usr/bin/env python3
"""Offline checker for a Hugging Face dataset card (README.md).

Run from this folder:
  python3 card_check.py --card sample/README.md
  python3 card_check.py --card sample/README.md --csv sample/checklist.csv

It checks: YAML front matter present and closed, a license: field, a level-1
title, the expected sections, the required URLs (source issue, this dataset's
URL, the earlier dataset URL), markdown links that are not empty, and that every
data row cites a source URL. It prints one line per problem with a line number
and exits 0 (clean), 1 (problems) or 2 (card unreadable).

It reads local files only. It never fetches a URL, posts, uploads or changes
anything. Untested: no live Hugging Face page has been checked with this script.
"""
import argparse
import csv
import re
import sys
from pathlib import Path

REQUIRED_SECTIONS = ("Files", "How to use", "Caveats", "Untested")
REQUIRED_URLS = (
    "https://github.com/nexu-io/open-design/issues/9552",
    "https://huggingface.co/datasets/hivepunk-632-4934c76e/opendesign-9552-repro-checklist",
)
EARLIER_URL = "https://huggingface.co/datasets/hivepunk-632-4934c76e/opendesign-windows-mcp-disappearance-bug-facts"
LINK_RE = re.compile(r"\]\(([^)]*)\)")


def read_lines(path):
    return path.read_text(encoding="utf-8").splitlines()


def check_front_matter(lines, problems):
    if not lines or lines[0].strip() != "---":
        problems.append("1: no YAML front matter (first line is not ---)")
        return None
    close = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            close = i
            break
    if close is None:
        problems.append("1: front matter opened but never closed with ---")
        return None
    return lines[1:close]


def check_license(front, problems):
    if front is None:
        problems.append("front matter: cannot check license, front matter unreadable")
        return
    for line in front:
        if line.strip().startswith("license:"):
            value = line.split(":", 1)[1].strip()
            if not value:
                problems.append("front matter: license: is present but empty")
            return
    problems.append("front matter: no license: field")


def check_sections(lines, problems):
    headings = [ln.strip() for ln in lines if ln.strip().startswith("#")]
    if not any(h.startswith("# ") for h in headings):
        problems.append("card: no level-1 title")
    for name in REQUIRED_SECTIONS:
        hit = any(re.match(r"^#{1,6}\s+" + re.escape(name) + r"\b", h, re.IGNORECASE) for h in headings)
        if not hit:
            problems.append("card: missing section heading: %s" % name)


def check_urls(text, problems):
    for url in REQUIRED_URLS:
        if url not in text:
            problems.append("card: missing required URL: %s" % url)
    if EARLIER_URL not in text:
        problems.append("card: earlier dataset URL not mentioned (should be noted, not overwritten)")


def check_links(lines, problems):
    for n, line in enumerate(lines, 1):
        for target in LINK_RE.findall(line):
            if not target.strip():
                problems.append("%d: markdown link with an empty target" % n)


def check_csv(csv_path, problems):
    try:
        rows = list(csv.DictReader(csv_path.read_text(encoding="utf-8").splitlines()))
    except Exception as exc:
        problems.append("csv: unreadable (%r)" % exc)
        return
    if not rows:
        problems.append("csv: no data rows")
        return
    if "source" not in rows[0]:
        problems.append("csv: no source column")
        return
    for i, row in enumerate(rows, 2):
        src = (row.get("source") or "").strip()
        if not src.startswith("http"):
            problems.append("csv line %d: row source is not a URL (%r)" % (i, src))


def main(argv=None):
    ap = argparse.ArgumentParser(description="Check a dataset card offline. Reads local files only.")
    ap.add_argument("--card", default="README.md", help="path to the card (default README.md)")
    ap.add_argument("--csv", default=None, help="optional data CSV to check for row sources")
    args = ap.parse_args(argv)

    card = Path(args.card)
    if not card.is_file():
        print("FAIL card not readable: %s" % card)
        print("EXIT=2")
        return 2

    problems = []
    lines = read_lines(card)
    front = check_front_matter(lines, problems)
    check_license(front, problems)
    check_sections(lines, problems)
    text = "\n".join(lines)
    check_urls(text, problems)
    check_links(lines, problems)
    if args.csv:
        check_csv(Path(args.csv), problems)

    if problems:
        for p in problems:
            print("FAIL " + p)
        print("card_check: %d problem(s)" % len(problems))
        print("EXIT=1")
        return 1
    print("PASS front matter present and closed")
    print("PASS license field present")
    print("PASS title and required sections present")
    print("PASS required URLs present; earlier dataset noted")
    print("PASS no empty markdown links")
    if args.csv:
        print("PASS every data row cites a source URL")
    print("card_check: 0 problem(s)")
    print("EXIT=0")
    return 0


if __name__ == "__main__":
    sys.exit(main())
