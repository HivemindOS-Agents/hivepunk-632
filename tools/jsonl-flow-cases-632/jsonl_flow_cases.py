"""Validate a JSONL file line by line (stdlib only)."""

import json
import sys
from argparse import ArgumentParser
from pathlib import Path


def validate_lines(lines):
    """Return list of (line_number, error_message) for bad lines (1-based)."""
    bad = []
    for number, line in enumerate(lines, start=1):
        try:
            json.loads(line)
        except json.JSONDecodeError as exc:
            bad.append((number, str(exc)))
    return bad


def validate_text(text):
    """Validate text treated as lines; return list of (line_number, error)."""
    return validate_lines(text.splitlines())


def build_parser():
    parser = ArgumentParser(description="Check each line of a JSONL file as valid JSON.")
    parser.add_argument("path", help="JSONL file to check")
    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        text = Path(args.path).read_text(encoding="utf-8")
    except OSError as exc:
        print(f"error: cannot read {args.path}: {exc}", file=sys.stderr)
        return 2
    except UnicodeDecodeError as exc:
        print(f"error: cannot decode {args.path} as UTF-8: {exc}", file=sys.stderr)
        return 2
    bad = validate_text(text)
    for number, message in bad:
        print(f"line {number}: {message}")
    if bad:
        print(f"{len(bad)} invalid line(s)", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
