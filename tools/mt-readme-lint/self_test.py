#!/usr/bin/env python3
"""Self-test for readme_check (stdlib only, no network, no args).
Run: python3 self_test.py - exits 0 only if every check passes.
UNTESTED as written: never run locally; host SELFTEST_OUTPUT.md
is sole proof. Fixtures: tempfile only, inside this folder."""
import json
import sys
import tempfile
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
import readme_check as rc  # noqa: E402

CLEAN = (
    "# My Tool\n\nSome intro.\n\n## Usage\nRun python3 tool.py <dir>.\n\n"
    "## Notes\nUNTESTED: not yet run against real READMEs.\n")
NO_TITLE = (
    "## Usage\nRun it.\n\n## Notes\nUNTESTED: note.\n")
BAD_TITLE = (
    "My Tool\n\n## Usage\nRun it.\n\n## Notes\nUNTESTED: note.\n")
NO_USAGE = (
    "# My Tool\n\n## Notes\nUNTESTED: note.\n")
EMPTY_USAGE = (
    "# My Tool\n\n## Usage\n\n## Notes\nUNTESTED: note.\n")
NO_UNTESTED = (
    "# My Tool\n\n## Usage\nRun it.\n\n## Notes\nAll done.\n")
LIMITATIONS_OK = (
    "# My Tool\n\n## How to run\nRun it.\n\n## Limitations\nOffline only.\n")
EMPTY_SECTION = CLEAN + "\n## Empty\n"
EMPTY_MIDDLE = (
    "# My Tool\n\n## Usage\nRun it.\n\n## Empty\n\n"
    "## Notes\nUNTESTED: note.\n")
NESTED_PARENT = (
    "# My Tool\n\n## Guide\n\n### Usage\nRun it.\n\n"
    "## Notes\nUNTESTED: note.\n")


def make_dir():
    return tempfile.TemporaryDirectory(prefix="mt-readme-tmp-", dir=str(BASE))


def write(tmp, rel, text):
    p = Path(tmp, rel)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")
    return p


def t_clean_passes():
    assert rc.lint_text(CLEAN) == [], rc.lint_text(CLEAN)
    assert rc.lint_text((BASE / "README.md").read_text(encoding="utf-8")) == [], rc.lint_text((BASE / "README.md").read_text(encoding="utf-8"))
    assert rc.lint_text(NESTED_PARENT) == [], rc.lint_text(NESTED_PARENT)
    assert rc.lint_text(LIMITATIONS_OK) == [], rc.lint_text(LIMITATIONS_OK)
    with make_dir() as tmp:
        write(tmp, "README.md", CLEAN)
        write(tmp, "sub/README.md", CLEAN)
        assert rc.main([tmp]) == 0
        assert rc.main(["--json", tmp]) == 0
        result = rc.scan_dir(tmp)
        assert result["totals"] == {"clean": 2, "files": 2, "files_with_problems": 0, "problems": 0}, result
        assert [f["file"] for f in result["files"]] == ["README.md", "sub/README.md"]


def t_missing_title():
    assert rc.lint_text(NO_TITLE) == ["title: missing top-level title"], rc.lint_text(NO_TITLE)
    assert rc.lint_text(BAD_TITLE) == ["title: missing top-level title"], rc.lint_text(BAD_TITLE)
    assert rc.lint_text("") == [
        "title: missing top-level title", "untested: missing UNTESTED or limitations note",
        "usage: missing Usage/How-to section"], rc.lint_text("")


def t_missing_or_empty_usage():
    assert rc.lint_text(NO_USAGE) == ["usage: missing Usage/How-to section"], rc.lint_text(NO_USAGE)
    assert rc.lint_text(EMPTY_USAGE) == [
        "empty-section: 'Usage' section empty",
        "usage: Usage/How-to section empty"], rc.lint_text(EMPTY_USAGE)


def t_missing_untested_note():
    assert rc.lint_text(NO_UNTESTED) == ["untested: missing UNTESTED or limitations note"], rc.lint_text(NO_UNTESTED)


def t_empty_sections():
    assert rc.lint_text(EMPTY_SECTION) == ["empty-section: 'Empty' section empty"], rc.lint_text(EMPTY_SECTION)
    assert rc.lint_text(EMPTY_MIDDLE) == ["empty-section: 'Empty' section empty"], rc.lint_text(EMPTY_MIDDLE)
    title_only = "# Only Title\n\n## Usage\nRun it.\n\n## Notes\nUNTESTED: note.\n"
    assert rc.lint_text(title_only) == [], rc.lint_text(title_only)


def t_parse_api():
    parsed = rc.parse_readme(CLEAN)
    assert [s["title"] for s in parsed["sections"]] == ["My Tool", "Usage", "Notes"], parsed
    assert rc.parse_readme("no headings")["sections"] == []
    assert rc.parse_readme(None)["headings"] == []


def t_cli_errors_and_exit_codes():
    with make_dir() as tmp:
        write(tmp, "README.md", NO_UNTESTED)
        assert rc.main([tmp]) == 1
    assert rc.main([]) == 2
    assert rc.main(["--bogus"]) == 2
    assert rc.main(["a", "b"]) == 2
    assert rc.main([str(BASE / "mt-readme-tmp-missing-xyz")]) == 1


def t_json_shape_stable():
    with make_dir() as tmp:
        write(tmp, "README.md", EMPTY_MIDDLE)
        result = rc.scan_dir(tmp)
        obj = json.loads(json.dumps(result, sort_keys=True))
        assert list(obj.keys()) == ["files", "totals"]
        assert obj["files"][0]["ok"] is False
        assert obj["totals"]["problems"] == 1
        assert obj["totals"]["clean"] == 0
        assert rc.scan_dir(tmp) == result


def t_readme_goal_and_no_network():
    for name in ("README.md", "GOAL.md"):
        text = (BASE / name).read_text(encoding="utf-8")
        for token in ("UNTESTED", "python3 self_test.py", "readme_check.py", "README.md", "Usage"):
            assert token in text, (name, token)
    banned = ["url" + "lib", "requ" + "ests", "sock" + "et", "ht" + "tp.client"]
    for fname in ("readme_check.py", "self_test.py"):
        src = (BASE / fname).read_text(encoding="utf-8")
        for bad in banned:
            assert bad not in src, (fname, bad)
    assert "TemporaryDirectory" in (BASE / "self_test.py").read_text(encoding="utf-8")


TESTS = [t_clean_passes, t_missing_title, t_missing_or_empty_usage,
         t_missing_untested_note, t_empty_sections, t_parse_api,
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
