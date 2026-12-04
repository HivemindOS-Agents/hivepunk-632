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


TESTS = [
    t_good_skill_no_problems,
    t_unclosed_front_matter_reported,
    t_lowercase_only_skill_md_reported,
    t_long_description_reported_and_short_ok,
    t_json_mode_matches_checker_and_pinned,
    t_examples_file_documents_all_worked_examples,
    t_examples_worked_examples_match_checker,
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
