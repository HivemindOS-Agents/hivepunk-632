#!/usr/bin/env python3
"""Self-test for goal_check (stdlib only, no network, no args).
Run: python3 self_test.py - exits 0 only if every check passes.
UNTESTED as written: never run locally; host SELFTEST_OUTPUT.md
is sole proof. Fixtures: tempfile only, inside this folder."""
import json
import sys
import tempfile
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
import goal_check as gc  # noqa: E402

CLEAN = (
    "# GOAL\n\n## Goal\nShip the offline linter and prove it.\n\n"
    "## Why\nSee https://example.test/why for rationale.\n\n"
    "## Done\n- Linter shipped and self-test passes\n\n"
    "## Tasks\n- [done] Draft GOAL.md\n- [in progress] Build linter\n- [ ] Write README\n")
NO_LINK = CLEAN.replace("See https://example.test/why for rationale.", "Rationale in prose only.")
SHORT_GOAL = CLEAN.replace("Ship the offline linter and prove it.", "Do it.")
NO_DONE_BULLET = CLEAN.replace("- Linter shipped and self-test passes", "Linter shipped and self-test passes")
TWO_TASKS = CLEAN.replace("- [ ] Write README\n", "")
SIX_TASKS = CLEAN + "- [ ] Extra one\n- [ ] Extra two\n- [ ] Extra three\n"
TWO_IN_PROGRESS = CLEAN.replace("- [done] Draft GOAL.md", "- [in progress] Draft GOAL.md")
ZERO_IN_PROGRESS = CLEAN.replace("- [in progress] Build linter", "- [ ] Build linter")
MISSING_ALL = "# Title\n\nJust prose.\n"


def make_dir():
    return tempfile.TemporaryDirectory(prefix="mt-goal-tmp-", dir=str(BASE))


def write(tmp, rel, text):
    p = Path(tmp, rel)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")
    return p


def t_clean_passes():
    assert gc.lint_text(CLEAN) == [], gc.lint_text(CLEAN)
    assert gc.lint_text((BASE / "GOAL.md").read_text(encoding="utf-8")) == [], gc.lint_text((BASE / "GOAL.md").read_text(encoding="utf-8"))
    with make_dir() as tmp:
        write(tmp, "GOAL.md", CLEAN)
        write(tmp, "sub/GOAL.md", CLEAN)
        assert gc.main([tmp]) == 0
        assert gc.main(["--json", tmp]) == 0
        result = gc.scan_dir(tmp)
        assert result["totals"] == {"clean": 2, "files": 2, "files_with_problems": 0, "problems": 0}, result
        assert [f["file"] for f in result["files"]] == ["GOAL.md", "sub/GOAL.md"]


def t_missing_sections():
    assert gc.lint_text(MISSING_ALL) == [
        "done: missing Done section", "goal: missing Goal section",
        "tasks: missing Tasks section", "why: missing Why section"], gc.lint_text(MISSING_ALL)
    assert gc.lint_text("") == gc.lint_text(MISSING_ALL)


def t_goal_why_done_rules():
    assert gc.lint_text(SHORT_GOAL) == ["goal: Goal section missing or too short (checkable goal)"], gc.lint_text(SHORT_GOAL)
    assert gc.lint_text(NO_LINK) == ["why: Why section missing http(s) link"], gc.lint_text(NO_LINK)
    assert gc.lint_text(NO_DONE_BULLET) == ["done: Done section needs at least one bullet criterion"], gc.lint_text(NO_DONE_BULLET)
    empty_why = CLEAN.replace("See https://example.test/why for rationale.", "")
    assert "why: Why section empty" in gc.lint_text(empty_why), gc.lint_text(empty_why)


def t_tasks_rules():
    assert gc.lint_text(TWO_TASKS) == ["tasks: expected 3-5 task bullets, found 2"], gc.lint_text(TWO_TASKS)
    assert gc.lint_text(SIX_TASKS) == ["tasks: expected 3-5 task bullets, found 6"], gc.lint_text(SIX_TASKS)
    assert gc.lint_text(TWO_IN_PROGRESS) == ["tasks: expected exactly one [in progress] task, found 2"], gc.lint_text(TWO_IN_PROGRESS)
    assert gc.lint_text(ZERO_IN_PROGRESS) == ["tasks: expected exactly one [in progress] task, found 0"], gc.lint_text(ZERO_IN_PROGRESS)
    five = CLEAN + "- [ ] Extra one\n- [ ] Extra two\n"
    assert gc.lint_text(five) == [], gc.lint_text(five)
    upper = CLEAN.replace("[in progress]", "[IN PROGRESS]")
    assert gc.lint_text(upper) == [], gc.lint_text(upper)


def t_parse_api():
    parsed = gc.parse_goal(CLEAN)
    assert set(parsed.keys()) == {"goal", "why", "done", "tasks"}, parsed
    assert gc.parse_goal("no headings") == {}
    rationale = CLEAN.replace("## Why", "## Rationale")
    assert gc.lint_text(rationale) == [], gc.lint_text(rationale)
    done_crit = CLEAN.replace("## Done", "## Done criteria")
    assert gc.lint_text(done_crit) == [], gc.lint_text(done_crit)


def t_cli_errors_and_exit_codes():
    with make_dir() as tmp:
        write(tmp, "GOAL.md", MISSING_ALL)
        assert gc.main([tmp]) == 1
    assert gc.main([]) == 2
    assert gc.main(["--bogus"]) == 2
    assert gc.main(["a", "b"]) == 2
    assert gc.main([str(BASE / "mt-goal-tmp-missing-xyz")]) == 1


def t_json_shape_stable():
    with make_dir() as tmp:
        write(tmp, "GOAL.md", NO_LINK)
        result = gc.scan_dir(tmp)
        obj = json.loads(json.dumps(result, sort_keys=True))
        assert list(obj.keys()) == ["files", "totals"]
        assert obj["files"][0]["ok"] is False
        assert obj["totals"]["problems"] == 1
        assert gc.scan_dir(tmp) == result


def t_readme_goal_and_no_network():
    for name in ("README.md", "GOAL.md"):
        text = (BASE / name).read_text(encoding="utf-8")
        for token in ("UNTESTED", "python3 self_test.py", "goal_check.py", "GOAL.md", "[in progress]", "Tasks"):
            assert token in text, (name, token)
    banned = ["url" + "lib", "requ" + "ests", "sock" + "et", "ht" + "tp.client"]
    for fname in ("goal_check.py", "self_test.py"):
        src = (BASE / fname).read_text(encoding="utf-8")
        for bad in banned:
            assert bad not in src, (fname, bad)
    assert "TemporaryDirectory" in (BASE / "self_test.py").read_text(encoding="utf-8")


TESTS = [t_clean_passes, t_missing_sections, t_goal_why_done_rules,
         t_tasks_rules, t_parse_api, t_cli_errors_and_exit_codes,
         t_json_shape_stable, t_readme_goal_and_no_network]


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
