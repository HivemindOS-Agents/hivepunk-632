"""Report per-row column-count mismatches vs the header row of a CSV file.

Exit codes: 0 clean, 1 mismatch found, 2 usage or I/O error.
"""

import argparse
import csv
import sys
from pathlib import Path


def find_mismatches(rows):
    """Return [(line_number, expected, actual), ...] for mismatching rows.

    rows: iterable of (line_number, row) pairs, e.g. built from
    csv.reader where line_number is reader.line_num after reading.
    Blank rows (empty list) are skipped. The first non-blank row is
    the header and defines the expected column count.
    """
    mismatches = []
    expected = None
    for line_number, row in rows:
        if not row:
            continue
        if expected is None:
            expected = len(row)
            continue
        if len(row) != expected:
            mismatches.append((line_number, expected, len(row)))
    return mismatches


def check_file(path):
    """Check the CSV file at path; return list of mismatch tuples.

    Raises OSError on I/O errors and UnicodeDecodeError on bad encoding.
    """
    rows = []
    with Path(path).open("r", newline="", encoding="utf-8") as handle:
        reader = csv.reader(handle)
        for row in reader:
            rows.append((reader.line_num, row))
    return find_mismatches(rows)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Report CSV rows whose column count differs from the header."
    )
    parser.add_argument("path", help="CSV file to check")
    args = parser.parse_args(argv)
    try:
        mismatches = check_file(args.path)
    except OSError as exc:
        print("error: " + str(exc), file=sys.stderr)
        return 2
    except UnicodeDecodeError as exc:
        print("error: " + str(exc), file=sys.stderr)
        return 2
    for line_number, expected, actual in mismatches:
        print("line " + str(line_number) + ": expected " + str(expected) + " columns, got " + str(actual))
    return 1 if mismatches else 0


if __name__ == "__main__":
    sys.exit(main())
