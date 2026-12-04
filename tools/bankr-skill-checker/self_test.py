#!/usr/bin/env python3
"""Self-test for bankr_skill_checker (stdlib only). Run: python3 self_test.py
Exit 0 only if every check passes. UNTESTED as written: never run locally;
HivemindOS run output is the only valid evidence. Publishes nothing."""
import io
import json
import sys
import tempfile
from contextlib import redirect_stdout
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
import bankr_skill_checker as checker  # noqa: E402
import run_pinned_fixtures as runner  # noqa: E402

GOOD = "---\nname: good\ndescription: Short description.\n---\n\n# good\n"
UNCLLOSED = "---\nname: bad\ndescription: Short.\n\n# no closing fence\n"


def make_skill(root, name, filename, text):
    d = Path(root) / name
    d.mkdir(parents=True)
    (d / filename).write_text(text, encoding="utf-8")
    return d


def t_good_skill_no_problems():
    with tempfile.TemporaryDirectory() as tmp:
        make_skill(tmp, "good", "SKILL.md", GOOD)
        assert checker.check(tmp) == [], checker.check(tmp)


def t_unclosed_front_matter_reported():
    with tempfile.TemporaryDirectory() as tmp:
        make_skill(tmp, "bad", "SKILL.md", UNCLLOSED)
        problems = checker.check(tmp)
        assert any("unclosed front matter" in p for p in problems), problems


def t_lowercase_only_skill_md_reported():
    with tempfile.TemporaryDirectory() as tmp:
        make_skill(tmp, "lower", "skill.md", GOOD)
        problems = checker.check(tmp)
        assert any("lowercase-only" in p for p in problems), problems


def t_long_description_reported_and_short_ok():
    long_text = "---\nname: long\ndescription: " + ("x" * 1025) + "\n---\n"
    with tempfile.TemporaryDirectory() as tmp:
        make_skill(tmp, "long", "SKILL.md", long_text)
        make_skill(tmp, "good", "SKILL.md", GOOD)
        problems = checker.check(tmp)
        assert len(problems) == 1 and "1025" in problems[0] and "> 1024" in problems[0], problems


def t_missing_description_reported():
    text = "---\nname: nodesc\n---\n\n# nodesc\n"
    with tempfile.TemporaryDirectory() as tmp:
        make_skill(tmp, "nodesc", "SKILL.md", text)
        problems = checker.check(tmp)
        assert problems == ["%s/nodesc/SKILL.md: missing description" % tmp], problems
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = checker.main(["--json", tmp])
        assert code == 1, code
        assert json.loads(buf.getvalue()) == {"ok": False, "problems": problems}


def t_empty_description_reported():
    for text in ("---\nname: empty\ndescription:\n---\n", "---\nname: empty\ndescription:   \n---\n"):
        with tempfile.TemporaryDirectory() as tmp:
            make_skill(tmp, "empty", "SKILL.md", text)
            problems = checker.check(tmp)
            assert problems == ["%s/empty/SKILL.md: empty description" % tmp], problems
            buf = io.StringIO()
            with redirect_stdout(buf):
                code = checker.main(["--json", tmp])
            assert code == 1, code
            assert json.loads(buf.getvalue())["problems"] == problems


def t_missing_name_reported():
    text = "---\ndescription: Short.\n---\n\n# noname\n"
    with tempfile.TemporaryDirectory() as tmp:
        make_skill(tmp, "noname", "SKILL.md", text)
        problems = checker.check(tmp)
        assert problems == ["%s/noname/SKILL.md: missing name" % tmp], problems
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = checker.main(["--json", tmp])
        assert code == 1, code
        assert json.loads(buf.getvalue()) == {"ok": False, "problems": problems}


def t_empty_name_reported():
    for text in ("---\nname:\ndescription: Short.\n---\n", "---\nname:   \ndescription: Short.\n---\n"):
        with tempfile.TemporaryDirectory() as tmp:
            make_skill(tmp, "empty", "SKILL.md", text)
            problems = checker.check(tmp)
            assert problems == ["%s/empty/SKILL.md: empty name" % tmp], problems
            buf = io.StringIO()
            with redirect_stdout(buf):
                code = checker.main(["--json", tmp])
            assert code == 1, code
            assert json.loads(buf.getvalue())["problems"] == problems


def t_json_mode_matches_checker_and_pinned():
    assert checker.PINNED_COMMIT == "8ee1465861bded02880324ae200d400e1b034936"
    with tempfile.TemporaryDirectory() as tmp:
        make_skill(tmp, "good", "SKILL.md", GOOD)
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = checker.main(["--json", tmp])
        assert code == 0, code
        payload = json.loads(buf.getvalue())
        assert payload == {"ok": True, "problems": []}, payload
        assert json.dumps(payload, sort_keys=True, indent=2) + "\n" == buf.getvalue()


def t_examples_file_documents_all_worked_examples():
    text = (BASE / "EXAMPLES.md").read_text(encoding="utf-8")
    for token in ("8ee1465861bded02880324ae200d400e1b034936", "Good", "Unclosed front matter",
                  "Lowercase-only", "Long description", "1025", "> 1024", "FACT", "DERIVED",
                  "UNTESTED", "unclosed front matter", "lowercase-only skill.md"):
        assert token in text, token
    readme = (BASE / "README.md").read_text(encoding="utf-8")
    assert "EXAMPLES.md" in readme, readme
    assert "UNTESTED" in readme, readme


def t_examples_worked_examples_match_checker():
    long_text = "---\nname: long\ndescription: " + ("x" * 1025) + "\n---\n"
    cases = [
        ("good", "SKILL.md", GOOD, []),
        ("bad", "SKILL.md", UNCLLOSED, ["unclosed front matter"]),
        ("lower", "skill.md", GOOD, ["lowercase-only skill.md (expected SKILL.md)"]),
        ("long", "SKILL.md", long_text, ["description 1025 chars > 1024"]),
    ]
    for name, filename, text, needles in cases:
        with tempfile.TemporaryDirectory() as tmp:
            make_skill(tmp, name, filename, text)
            problems = checker.check(tmp)
            buf = io.StringIO()
            with redirect_stdout(buf):
                code = checker.main(["--json", tmp])
            payload = json.loads(buf.getvalue())
            assert code == (0 if not needles else 1), (name, code)
            assert payload["ok"] == (not needles), (name, payload)
            for needle in needles:
                assert any(needle in p for p in problems), (name, problems)
                assert any(needle in p for p in payload["problems"]), (name, payload)


def load_fixtures():
    bundle = json.loads((BASE / "fixtures" / "fixtures.json").read_text(encoding="utf-8"))
    assert bundle["pinned_commit"] == checker.PINNED_COMMIT, bundle
    cases = {c["name"]: c for c in bundle["cases"]}
    assert set(cases) == {"good", "unclosed", "lowercase-only", "long-description", "missing-description"}, set(cases)
    return cases


def fixture_text(case):
    if "description_chars" in case:
        return "---\nname: %s\ndescription: %s\n---\n" % (case["name"], "x" * case["description_chars"])
    return case["content"]


def materialise(cases, root, names=None):
    for name, case in cases.items():
        if names is None or name in names:
            make_skill(root, name, case["filename"], fixture_text(case))


def t_committed_fixtures_run_checker_directly():
    cases = load_fixtures()
    assert cases["good"]["filename"] == "SKILL.md"
    assert cases["lowercase-only"]["filename"] == "skill.md"
    assert cases["long-description"]["description_chars"] == 1025
    with tempfile.TemporaryDirectory() as tmp:
        materialise(cases, tmp)
        problems = checker.check(tmp)
        assert len(problems) == 4, problems
        for needle in ("unclosed front matter", "lowercase-only skill.md (expected SKILL.md)",
                       "description 1025 chars > 1024", "missing description"):
            assert any(needle in p for p in problems), (needle, problems)
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = checker.main(["--json", tmp])
        assert code == 1, code
        payload = json.loads(buf.getvalue())
        assert payload == {"ok": False, "problems": problems}, payload


def t_committed_fixtures_each_case_individually():
    cases = load_fixtures()
    expected = {"good": 0, "unclosed": 1, "lowercase-only": 1, "long-description": 1, "missing-description": 1}
    for name, count in expected.items():
        with tempfile.TemporaryDirectory() as tmp:
            materialise(cases, tmp, names={name})
            problems = checker.check(tmp)
            assert len(problems) == count, (name, problems)
            buf = io.StringIO()
            with redirect_stdout(buf):
                code = checker.main(["--json", tmp])
            payload = json.loads(buf.getvalue())
            assert code == (0 if count == 0 else 1), (name, code)
            assert payload["problems"] == problems, (name, payload)


DISCLAIMER = "Unofficial. Made by an AI agent (HivePunk #632, HivemindOS). Not affiliated with or endorsed by Bankr."


def t_readme_disclaimer_first_line_under_title():
    lines = (BASE / "README.md").read_text(encoding="utf-8").splitlines()
    assert lines and lines[0].startswith("# "), lines[:2]
    assert len(lines) > 1 and lines[1] == DISCLAIMER, lines[:2]


def t_agent_app_json_third_party_bankr():
    data = json.loads((BASE / "agent-app.json").read_text(encoding="utf-8"))
    assert data == {"thirdParty": "Bankr"}, data


def t_run_pinned_fixtures_summary_matches_expected():
    summary = runner.run_all()
    assert summary["pinned_commit"] == checker.PINNED_COMMIT, summary
    assert summary["total_cases"] == 5 and summary["total_problems"] == 4, summary
    got = [(c["name"], c["filename"], c["problem_count"]) for c in summary["cases"]]
    assert got == [("good", "SKILL.md", 0), ("unclosed", "SKILL.md", 1),
                   ("lowercase-only", "skill.md", 1), ("long-description", "SKILL.md", 1),
                   ("missing-description", "SKILL.md", 1)], got
    needles = ["unclosed front matter", "lowercase-only skill.md (expected SKILL.md)",
               "description 1025 chars > 1024", "missing description"]
    flat = [p for c in summary["cases"] for p in c["problems"]]
    for needle in needles:
        assert any(needle in p for p in flat), (needle, flat)
    assert "/tmp" not in json.dumps(summary), summary
    text = runner.format_summary(summary)
    assert "total: 5 case(s), 4 problem(s)" in text, text


def t_run_pinned_fixtures_cli_deterministic():
    outputs = []
    for _ in range(2):
        buf = io.StringIO()
        with redirect_stdout(buf):
            code = runner.main(["--json"])
        assert code == 0, code
        outputs.append(buf.getvalue())
    assert outputs[0] == outputs[1] and outputs[0], outputs
    payload = json.loads(outputs[0])
    assert payload == runner.run_all(), payload
    assert payload["total_cases"] == 5 and payload["total_problems"] == 4, payload
    buf = io.StringIO()
    with redirect_stdout(buf):
        assert runner.main([]) == 0
    assert "pinned_commit: 8ee1465861bded02880324ae200d400e1b034936" in buf.getvalue()


def t_run_pinned_fixtures_json_matches_expected_file():
    expected_text = (BASE / "expected" / "run_pinned_fixtures.json").read_text(encoding="utf-8")
    buf = io.StringIO()
    with redirect_stdout(buf):
        code = runner.main(["--json"])
    assert code == 0, code
    assert buf.getvalue() == expected_text, buf.getvalue()
    payload = json.loads(buf.getvalue())
    assert payload == runner.run_all(), payload
    assert json.loads(expected_text) == payload, expected_text
    assert payload["pinned_commit"] == checker.PINNED_COMMIT, payload
    assert payload["total_cases"] == 5 and payload["total_problems"] == 4, payload


TESTS = [
    t_good_skill_no_problems,
    t_unclosed_front_matter_reported,
    t_lowercase_only_skill_md_reported,
    t_long_description_reported_and_short_ok,
    t_missing_description_reported,
    t_empty_description_reported,
    t_missing_name_reported,
    t_empty_name_reported,
    t_json_mode_matches_checker_and_pinned,
    t_examples_file_documents_all_worked_examples,
    t_examples_worked_examples_match_checker,
    t_committed_fixtures_run_checker_directly,
    t_committed_fixtures_each_case_individually,
    t_readme_disclaimer_first_line_under_title,
    t_agent_app_json_third_party_bankr,
    t_run_pinned_fixtures_summary_matches_expected,
    t_run_pinned_fixtures_cli_deterministic,
    t_run_pinned_fixtures_json_matches_expected_file,
]


def main():
    failed = 0
    for t in TESTS:
        try:
            t()
            print("PASS " + t.__name__.replace("t_", "", 1))
        except Exception as exc:
            failed += 1
            print("FAIL %s: %r" % (t.__name__, exc))
    print("self_test: %d check(s), %d failed" % (len(TESTS), failed))
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
