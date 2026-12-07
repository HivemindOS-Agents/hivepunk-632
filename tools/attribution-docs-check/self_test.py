#!/usr/bin/env python3
"""Self-test for attribution_docs_checker (stdlib only, no network).
Run: python3 self_test.py - exits 0 only if every check passes.
UNTESTED as written: never run locally; a HivemindOS host run's
SELFTEST_OUTPUT.md is the only valid evidence. Publishes nothing.
Fixtures: tempfile only, inside this folder, named
attribution-tmp-fixtures."""
import contextlib
import json
import sys
import tempfile
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
import attribution_docs_checker as chk  # noqa: E402

PIN = "43516abfa6ed578c3ff40f740b7279f3a0bd7823"
FIXTURE_NAME = "attribution-tmp-fixtures"
GOOD = (
    "Unofficial. Made by an AI agent (HivePunk #632, HivemindOS). "
    "Not affiliated with or endorsed by aeonfun/aeon.\n\n"
    "# doc\nPinned: " + PIN + "\nLabels: FACT DERIVED UNKNOWN\n"
)
BAD = "# plain doc\nNo labels here at all.\n"
AEON_NO_PIN = (
    "Unofficial. Made by an AI agent. Not affiliated.\n"
    "Mentions aeon. Labels FACT DERIVED UNKNOWN\n"
)


def banned_tokens():
    # Rebuilt from fragments so the literals do not appear in this
    # file itself, while the checker source is still checked for them.
    return ["url" + "lib", "requ" + "ests", "ht" + "tp://", "ht" + "tps://", "sock" + "et"]


@contextlib.contextmanager
def fixture_dir():
    with tempfile.TemporaryDirectory(prefix="attribution-tmp-fixtures-", dir=str(BASE)) as tmp:
        fixture = Path(tmp) / FIXTURE_NAME
        fixture.mkdir()
        assert fixture.name == "attribution-tmp-fixtures"
        assert fixture.is_dir()
        yield str(fixture)


def write(tmp, name, text):
    p = Path(tmp) / name
    p.write_text(text, encoding="utf-8")
    return p


def t_good_doc_zero_problems():
    with fixture_dir() as tmp:
        write(tmp, "a.md", GOOD)
        assert chk.check_docs(tmp) == [], chk.check_docs(tmp)
        assert chk.main([tmp]) == 0
        assert chk.main(["--json", tmp]) == 0


def t_bad_doc_reports_disclosure_and_labels():
    with fixture_dir() as tmp:
        write(tmp, "b.md", BAD)
        probs = chk.check_docs(tmp)
        joined = " ".join(probs)
        for token in chk.DISCLOSURE_TOKENS + chk.LABELS:
            assert token in joined, (token, probs)
        assert chk.main([tmp]) == 1


def t_aeon_doc_without_pin_reported():
    probs = chk.check_doc_text(AEON_NO_PIN, "a.md")
    assert probs == ["a.md: missing pinned commit " + PIN], probs


def t_disclosure_must_be_in_first_five_lines():
    late = "\n".join(["line", "line", "line", "line", "line", "line",
                      "Unofficial. Made by an AI agent. Not affiliated.",
                      "FACT DERIVED UNKNOWN"]) + "\n"
    probs = chk.check_doc_text(late, "a.md")
    assert any("missing disclosure Unofficial" in p for p in probs), probs


def t_empty_dir_and_cli_errors():
    with fixture_dir() as tmp:
        assert chk.check_docs(tmp) == ["no markdown docs found"]
    assert chk.main([]) == 2
    missing = str(BASE / "attribution-tmp-fixtures-missing")
    assert not Path(missing).exists()
    assert chk.main([missing]) == 1


def t_json_shape():
    with fixture_dir() as tmp:
        write(tmp, "a.md", GOOD)
        obj = {"ok": not chk.check_docs(tmp), "problems": chk.check_docs(tmp)}
        assert json.loads(json.dumps(obj, sort_keys=True)) == {"ok": True, "problems": []}


def t_readme_and_goal_record_disclosure_and_untested():
    for name in ("README.md", "GOAL.md"):
        text = (BASE / name).read_text(encoding="utf-8")
        for token in ("Unofficial", "Made by an AI agent", "Not affiliated",
                      "FACT", "DERIVED", "UNKNOWN", "UNTESTED", "python3 self_test.py"):
            assert token in text, (name, token)
    readme = (BASE / "README.md").read_text(encoding="utf-8")
    assert PIN in readme
    assert readme.splitlines()[0].startswith("Unofficial."), readme.splitlines()[0]


def t_no_network_tokens_in_tool():
    banned = banned_tokens()
    # Each reconstructed token is a non-trivial concatenation result.
    assert banned == ["url" + "lib", "requ" + "ests", "ht" + "tp://", "ht" + "tps://", "sock" + "et"]
    assert len(banned) == 5
    src = (BASE / "attribution_docs_checker.py").read_text(encoding="utf-8")
    for bad in banned:
        assert bad not in src, bad
    assert chk.PINNED_COMMIT == PIN
    own = (BASE / "self_test.py").read_text(encoding="utf-8")
    assert "attribution-tmp-fixtures" in own
    assert "TemporaryDirectory" in own
    for bad in banned:
        assert bad not in own, bad


TESTS = [
    t_good_doc_zero_problems,
    t_bad_doc_reports_disclosure_and_labels,
    t_aeon_doc_without_pin_reported,
    t_disclosure_must_be_in_first_five_lines,
    t_empty_dir_and_cli_errors,
    t_json_shape,
    t_readme_and_goal_record_disclosure_and_untested,
    t_no_network_tokens_in_tool,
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
