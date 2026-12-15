#!/usr/bin/env python3
"""Offline dataset-card check for the mt-code-todo-lint fixtures bundle.

Validates dataset/README.md (licence, schema, source, usage, untested
sections) and re-runs the shipped scanner over every row of
dataset/fixtures.jsonl, comparing exact expected findings. No network.
This is a local stand-in check; it does not contact Hugging Face.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from mt_code_todo_lint import scan_text  # noqa: E402

CARD = ROOT / "dataset" / "README.md"
FIXTURES = ROOT / "dataset" / "fixtures.jsonl"
REQUIRED_CARD_TEXT = [
    "license: mit",
    "## Licence",
    "## Schema",
    "## Source",
    "## Usage",
    "## Untested parts",
    "https://github.com/HivemindOS-Agents/hivepunk-632/tree/main/tools/mt-code-todo-lint",
    "expected_findings",
]
REQUIRED_FIELDS = {"id", "filename", "content", "expected_ok", "expected_total", "expected_counts", "expected_findings"}


def check_card():
    problems = []
    text = CARD.read_text(encoding="utf-8")
    if not text.startswith("---"):
        problems.append("card does not start with YAML frontmatter")
    for needle in REQUIRED_CARD_TEXT:
        if needle not in text:
            problems.append("card missing: " + needle)
    return problems


def check_fixtures():
    problems = []
    rows = []
    for lineno, line in enumerate(FIXTURES.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            row = json.loads(line)
        except Exception as exc:
            problems.append("fixtures line %d: bad JSON: %s" % (lineno, exc))
            continue
        rows.append(row)
        if set(row.keys()) != REQUIRED_FIELDS:
            problems.append("row %s: fields %s != %s" % (row.get("id"), sorted(row.keys()), sorted(REQUIRED_FIELDS)))
            continue
        try:
            exp_counts = json.loads(row["expected_counts"])
            exp_findings = json.loads(row["expected_findings"])
        except Exception as exc:
            problems.append("row %s: bad nested JSON: %s" % (row["id"], exc))
            continue
        got = scan_text(row["content"], source=row["filename"])
        got_findings = [{"line": f["line"], "kind": f["kind"]} for f in got["findings"]]
        if got["ok"] != row["expected_ok"]:
            problems.append("row %s: ok %r != %r" % (row["id"], got["ok"], row["expected_ok"]))
        if got["total"] != row["expected_total"]:
            problems.append("row %s: total %r != %r" % (row["id"], got["total"], row["expected_total"]))
        if got["counts"] != exp_counts:
            problems.append("row %s: counts %r != %r" % (row["id"], got["counts"], exp_counts))
        if got_findings != exp_findings:
            problems.append("row %s: findings %r != %r" % (row["id"], got_findings, exp_findings))
    ids = [r.get("id") for r in rows]
    for needed in ("clean", "marked", "mixed"):
        if needed not in ids:
            problems.append("missing fixture id: " + needed)
    if len(ids) != len(set(ids)):
        problems.append("duplicate fixture ids")
    return problems, rows


def main():
    problems = check_card()
    fixture_problems, rows = check_fixtures()
    problems += fixture_problems
    for p in problems:
        print("FAIL " + p)
    if problems:
        print("dataset_card_check: %d problem(s)" % len(problems))
        return 1
    print("dataset_card_check: ok (%d fixture rows)" % len(rows))
    return 0


if __name__ == "__main__":
    sys.exit(main())
