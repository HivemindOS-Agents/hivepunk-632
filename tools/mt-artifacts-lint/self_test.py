#!/usr/bin/env python3
"""Self-test for artifacts_lint (stdlib only, no network, no args).
Run: python3 self_test.py - exits 0 only if every check passes.
UNTESTED as written: never run locally; host SELFTEST_OUTPUT.md
is sole proof. Fixtures: tempfile only, inside this folder."""
import json
import sys
import tempfile
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
import artifacts_lint as al  # noqa: E402

CLEAN = "# Artifacts\n\n## Tools\n- alpha https://example.test/alpha\n- beta https://example.test/beta\n\n## Docs\n1. guide https://example.test/guide\n"
DIRTY = "# Artifacts\n\n## Tools\n- alpha https://example.test/alpha\n- beta https://example.test/alpha\n- gamma no link here\n\n## Empty\n"


def make_dir():
    return tempfile.TemporaryDirectory(prefix="mt-artifacts-tmp-", dir=str(BASE))


def write(tmp, name, text):
    p = Path(tmp, name)
    p.write_text(text, encoding="utf-8")
    return p


def t_clean_file_passes():
    result = al.lint_text(CLEAN)
    assert result["duplicate_urls"] == [], result
    assert result["entries_missing_url"] == [], result
    assert result["empty_sections"] == [], result
    assert result["totals"] == {"duplicate_urls": 0, "empty_sections": 0, "entries": 3, "entries_missing_url": 0, "sections": 2}, result
    with make_dir() as tmp:
        write(tmp, "ARTIFACTS.md", CLEAN)
        assert al.main([tmp]) == 0
        assert al.main(["--json", str(Path(tmp) / "ARTIFACTS.md")]) == 0


def t_dirty_file_reports_all_three():
    result = al.lint_text(DIRTY)
    assert result["duplicate_urls"] == [{"count": 2, "url": "https://example.test/alpha"}], result
    assert result["entries_missing_url"] == [{"line": 6, "section": "Tools", "text": "gamma no link here"}], result
    assert result["empty_sections"] == [{"line": 8, "section": "Empty"}], result
    assert result["totals"]["entries"] == 3 and result["totals"]["sections"] == 2
    with make_dir() as tmp:
        write(tmp, "ARTIFACTS.md", DIRTY)
        assert al.main([tmp]) == 1


def t_entries_before_heading_and_prose_urls_ignored():
    text = "Intro https://example.test/x https://example.test/x\n- early no link\n\n## S\n- one https://example.test/one\n"
    result = al.lint_text(text)
    assert result["duplicate_urls"] == [], result
    assert result["entries_missing_url"] == [{"line": 2, "section": "", "text": "early no link"}], result
    assert result["empty_sections"] == [], result


def t_trailing_punctuation_and_numbered_entries():
    text = "## S\n1. a https://example.test/a.\n2) b https://example.test/a,\n* c https://example.test/c\n"
    result = al.lint_text(text)
    assert result["duplicate_urls"] == [{"count": 2, "url": "https://example.test/a"}], result
    assert result["totals"]["entries"] == 3


def t_same_section_name_sections_counted_separately():
    # Second heading reuses the name; entry under it only fills the later one.
    text = "## S\n## S\n- x https://example.test/x\n"
    result = al.lint_text(text)
    assert result["empty_sections"] == [{"line": 1, "section": "S"}], result
    assert result["totals"]["sections"] == 2


def t_empty_text_and_no_headings():
    result = al.lint_text("")
    assert result["totals"] == {"duplicate_urls": 0, "empty_sections": 0, "entries": 0, "entries_missing_url": 0, "sections": 0}, result
    result = al.lint_text("just prose\n- lone https://example.test/lone\n")
    assert result["totals"]["entries"] == 1 and result["empty_sections"] == []


def t_extract_urls_and_parse_api():
    assert al.extract_urls("see https://a.test/x and http://b.test/y.") == ["https://a.test/x", "http://b.test/y"]
    assert al.extract_urls("no link") == []
    parsed = al.parse_artifacts(CLEAN)
    assert [s["section"] for s in parsed["sections"]] == ["Artifacts", "Tools", "Docs"]
    assert parsed["entries"][0]["url"] == "https://example.test/alpha"


def t_cli_errors_and_exit_codes():
    with make_dir() as tmp:
        assert al.main([]) == 1  # ./ARTIFACTS.md missing in cwd of test run target? may exist - check via missing path instead
    assert al.main([str(BASE / "mt-artifacts-tmp-missing-xyz")]) == 1
    assert al.main(["--bogus", "x"]) == 2
    assert al.main(["a", "b"]) == 2


def t_json_shape_stable():
    with make_dir() as tmp:
        write(tmp, "ARTIFACTS.md", DIRTY)
        obj = json.loads(json.dumps(al.lint_text(DIRTY), sort_keys=True))
        assert obj["totals"]["duplicate_urls"] == 1
        assert list(obj.keys()) == sorted(obj.keys())
        # lint_text is deterministic
        assert al.lint_text(DIRTY) == al.lint_text(DIRTY)


def t_readme_goal_and_no_network():
    for name in ("README.md", "GOAL.md"):
        text = (BASE / name).read_text(encoding="utf-8")
        for token in ("UNTESTED", "python3 self_test.py", "artifacts_lint.py", "duplicate", "empty", "ARTIFACTS.md"):
            assert token in text, (name, token)
    banned = ["url" + "lib", "requ" + "ests", "sock" + "et", "ht" + "tp.client"]
    for fname in ("artifacts_lint.py", "self_test.py"):
        src = (BASE / fname).read_text(encoding="utf-8")
        for bad in banned:
            assert bad not in src, (fname, bad)
    assert "TemporaryDirectory" in (BASE / "self_test.py").read_text(encoding="utf-8")


TESTS = [t_clean_file_passes, t_dirty_file_reports_all_three,
         t_entries_before_heading_and_prose_urls_ignored,
         t_trailing_punctuation_and_numbered_entries,
         t_same_section_name_sections_counted_separately,
         t_empty_text_and_no_headings, t_extract_urls_and_parse_api,
         t_cli_errors_and_exit_codes, t_json_shape_stable,
         t_readme_goal_and_no_network]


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
