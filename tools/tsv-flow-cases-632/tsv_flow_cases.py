"""Check a TSV file for column-count mismatches against its header."""

import argparse
import csv
import io
import sys
from pathlib import Path


def check_text(text):
    """Return a list of (line_number, expected, actual) mismatches.

    Line numbers are 1-based and refer to physical rows read by the
    csv reader. Blank rows (empty lines) are skipped. An empty file
    has no header and no mismatches.
    """
    reader = csv.reader(io.StringIO(text), delimiter="\t")
    expected = None
    mismatches = []
    for line_number, row in enumerate(reader, start=1):
        if expected is None:
            expected = len(row)
            continue
        if row == []:
            continue
        if len(row) != expected:
            mismatches.append((line_number, expected, len(row)))
    return mismatches


def main(argv=None):
    parser = argparse.ArgumentParser(description="Check TSV column counts against the header.")
    parser.add_argument("path", help="TSV file to check, or '-' for standard input")
    args = parser.parse_args(argv)
    try:
        if args.path == "-":
            text = sys.stdin.read()
        else:
            text = Path(args.path).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    mismatches = check_text(text)
    for line_number, expected, actual in mismatches:
        print(f"line {line_number}: expected {expected} columns, got {actual}")
    return 1 if mismatches else 0


if __name__ == "__main__":
    sys.exit(main())
