#!/usr/bin/env python3
"""Run bankr_skill_checker over committed pinned fixtures (stdlib only).

Loads fixtures/fixtures.json, materializes each case in a temp
dir, runs bankr_skill_checker.check, and prints a deterministic
summary. Temp paths are stripped so output is stable.
Usage: python3 run_pinned_fixtures.py [--json]
Exit 0 always on a successful run (problems are reported in the
summary, not treated as this runner failing). Publishes nothing.
UNTESTED as written: never run locally; HivemindOS output only.
"""
import json
import sys
import tempfile
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
import bankr_skill_checker as checker  # noqa: E402

FIXTURES = BASE / "fixtures" / "fixtures.json"


def fixture_text(case):
    if "description_chars" in case:
        return "---\nname: %s\ndescription: %s\n---\n" % (
            case["name"], "x" * case["description_chars"])
    return case["content"]


def _normalise(problems, root):
    prefix = str(root) + "/"
    return [p.replace(prefix, "") for p in problems]


def run_all(bundle=None):
    """Return deterministic summary dict for all fixture cases."""
    if bundle is None:
        bundle = json.loads(FIXTURES.read_text(encoding="utf-8"))
    cases_out = []
    for case in bundle["cases"]:
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp) / case["name"]
            d.mkdir(parents=True)
            (d / case["filename"]).write_text(fixture_text(case), encoding="utf-8")
            problems = _normalise(checker.check(tmp), tmp)
        cases_out.append({
            "name": case["name"],
            "filename": case["filename"],
            "problem_count": len(problems),
            "problems": problems,
        })
    return {
        "pinned_commit": bundle["pinned_commit"],
        "cases": cases_out,
        "total_cases": len(cases_out),
        "total_problems": sum(c["problem_count"] for c in cases_out),
    }


def format_summary(summary):
    lines = ["pinned_commit: %s" % summary["pinned_commit"]]
    for c in summary["cases"]:
        lines.append("case %s (%s): %d problem(s)" % (
            c["name"], c["filename"], c["problem_count"]))
        for p in c["problems"]:
            lines.append("PROBLEM " + p)
    lines.append("total: %d case(s), %d problem(s)" % (
        summary["total_cases"], summary["total_problems"]))
    return "\n".join(lines) + "\n"


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    json_mode = "--json" in args
    summary = run_all()
    if json_mode:
        print(json.dumps(summary, sort_keys=True, indent=2))
    else:
        sys.stdout.write(format_summary(summary))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
