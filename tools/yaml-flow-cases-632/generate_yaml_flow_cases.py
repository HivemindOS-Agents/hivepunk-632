#!/usr/bin/env python3
"""Generate a CSV of YAML flow-sequence edge cases.

Stdlib only. Each row is a small, self-contained YAML fragment with the
status a YAML parser (or a frontmatter guard) should report for it.
"""
from __future__ import annotations

import argparse
import csv
import io
import sys
from pathlib import Path

FIELDS = ["id", "title", "yaml_snippet", "expected_status", "expected_issue", "suggested_fix"]


def cases() -> list[dict[str, str]]:
    return [
        {"id": "01", "title": "unterminated flow sequence (bracket)", "yaml_snippet": "tags: [alpha, beta", "expected_status": "invalid", "expected_issue": "unterminated_flow_sequence", "suggested_fix": "Quote it: tags: '[alpha, beta' or close it: tags: [alpha, beta]"},
        {"id": "02", "title": "unterminated flow mapping (brace)", "yaml_snippet": "meta: {owner: team-a", "expected_status": "invalid", "expected_issue": "unterminated_flow_mapping", "suggested_fix": "Quote it: meta: '{owner: team-a' or close it: meta: {owner: team-a}"},
        {"id": "03", "title": "valid flow sequence", "yaml_snippet": "tags: [alpha, beta]", "expected_status": "valid", "expected_issue": "", "suggested_fix": ""},
        {"id": "04", "title": "valid flow mapping", "yaml_snippet": "meta: {owner: team-a, tier: 2}", "expected_status": "valid", "expected_issue": "", "suggested_fix": ""},
        {"id": "05", "title": "valid block sequence entries", "yaml_snippet": "tags:\n  - alpha\n  - beta", "expected_status": "valid", "expected_issue": "", "suggested_fix": ""},
        {"id": "06", "title": "valid block mapping entries", "yaml_snippet": "meta:\n  owner: team-a\n  tier: 2", "expected_status": "valid", "expected_issue": "", "suggested_fix": ""},
        {"id": "07", "title": "quoted bracket-led plain value", "yaml_snippet": "title: \"[draft] notes\"", "expected_status": "valid", "expected_issue": "", "suggested_fix": ""},
        {"id": "08", "title": "unquoted bracket-led plain value", "yaml_snippet": "title: [draft] notes", "expected_status": "invalid", "expected_issue": "unterminated_flow_sequence", "suggested_fix": "Quote it: title: '[draft] notes'"},
        {"id": "09", "title": "mismatched closer: bracket opened, brace closed", "yaml_snippet": "tags: [alpha, beta}", "expected_status": "invalid", "expected_issue": "mismatched_closer", "suggested_fix": "Use matching closers: tags: [alpha, beta]"},
        {"id": "10", "title": "mismatched closer: brace opened, bracket closed", "yaml_snippet": "meta: {owner: team-a]", "expected_status": "invalid", "expected_issue": "mismatched_closer", "suggested_fix": "Use matching closers: meta: {owner: team-a}"},
        {"id": "11", "title": "nested valid flow collections", "yaml_snippet": "groups: [[a, b], [c]]", "expected_status": "valid", "expected_issue": "", "suggested_fix": ""},
        {"id": "12", "title": "nested unterminated inner flow sequence", "yaml_snippet": "groups: [[a, b], [c]", "expected_status": "invalid", "expected_issue": "unterminated_flow_sequence", "suggested_fix": "Add the missing closer: groups: [[a, b], [c]]"},
        {"id": "13", "title": "empty flow sequence", "yaml_snippet": "tags: []", "expected_status": "valid", "expected_issue": "", "suggested_fix": ""},
        {"id": "14", "title": "empty flow mapping", "yaml_snippet": "meta: {}", "expected_status": "valid", "expected_issue": "", "suggested_fix": ""},
        {"id": "15", "title": "single unterminated opener only", "yaml_snippet": "tags: [", "expected_status": "invalid", "expected_issue": "unterminated_flow_sequence", "suggested_fix": "Quote it or convert to block entries: tags:\n  - ..."},
        {"id": "16", "title": "block entries from a bracket-led value", "yaml_snippet": "tags:\n  - '[draft] notes'", "expected_status": "valid", "expected_issue": "", "suggested_fix": ""},
    ]


def render_csv() -> str:
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=FIELDS, lineterminator="\n")
    writer.writeheader()
    writer.writerows(cases())
    return out.getvalue()


def write_csv(path: Path) -> int:
    path.write_text(render_csv(), encoding="utf-8")
    return len(cases())


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate YAML flow-sequence edge cases as CSV.")
    parser.add_argument("-o", "--output", default="yaml_flow_cases.csv", help="Output CSV path (default: yaml_flow_cases.csv)")
    parser.add_argument("--stdout", action="store_true", help="Write CSV to stdout instead of a file")
    args = parser.parse_args(argv)
    if args.stdout:
        sys.stdout.write(render_csv())
    else:
        count = write_csv(Path(args.output))
        print(f"Wrote {count} rows to {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
