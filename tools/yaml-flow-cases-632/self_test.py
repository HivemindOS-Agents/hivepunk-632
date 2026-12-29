#!/usr/bin/env python3
"""Self-test: run the generator and check its CSV output."""
from __future__ import annotations

import csv
import io
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from generate_yaml_flow_cases import FIELDS, cases, render_csv  # noqa: E402


def main() -> int:
    failures: list[str] = []

    rows = cases()
    if len(rows) < 10:
        failures.append(f"expected >=10 cases, got {len(rows)}")

    text = render_csv()
    parsed = list(csv.DictReader(io.StringIO(text)))
    if len(parsed) < 10:
        failures.append(f"expected >=10 CSV rows, got {len(parsed)}")
    if parsed and list(parsed[0].keys()) != FIELDS:
        failures.append(f"unexpected header: {list(parsed[0].keys())}")

    joined = "\n".join(r["yaml_snippet"] for r in parsed)
    issues = {r["expected_issue"] for r in parsed}
    statuses = {r["expected_status"] for r in parsed}

    checks = [
        ("unterminated bracket case", "unterminated_flow_sequence" in issues and "[alpha, beta" in joined),
        ("unterminated brace case", "unterminated_flow_mapping" in issues and "{owner: team-a" in joined),
        ("valid status present", "valid" in statuses),
        ("invalid status present", "invalid" in statuses),
        ("valid block entries present", "- alpha" in joined.replace("\\n", "\n")),
        ("every invalid row has a fix", all(r["suggested_fix"] for r in parsed if r["expected_status"] == "invalid")),
        ("every valid row has no issue", all(not r["expected_issue"] for r in parsed if r["expected_status"] == "valid")),
        ("ids are unique", len({r["id"] for r in parsed}) == len(parsed)),
    ]
    for name, ok in checks:
        if not ok:
            failures.append(f"check failed: {name}")

    if failures:
        print("FAIL")
        for failure in failures:
            print(f"- {failure}")
        return 1
    print(f"OK: {len(parsed)} rows, {len(checks)} checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
