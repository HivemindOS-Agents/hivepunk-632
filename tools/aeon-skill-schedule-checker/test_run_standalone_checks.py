#!/usr/bin/env python3
"""Standalone test for run_standalone_checks.py (stdlib only).

Run from the tool folder: python3 test_run_standalone_checks.py
Exit 0 only if every check holds. UNTESTED until run; not run
by the host self-test, which only runs self_test.py. Publishes
and posts nothing.

Verifies, without running the full aggregation (never calls
runner.main() with no arguments): the expected script list is
a list of .py names, every listed script exists in this folder,
the expected list exactly matches the standalone scripts
present (now including this test itself), self_test.py and
check_real_checkout.py are excluded, a missing listed script
fails (runner.run_one returns 2), and an unknown script name is
rejected (runner.main returns 2).
"""
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
import run_standalone_checks as runner  # noqa: E402

SELF = Path(__file__).name
# Standalone candidates present in this folder: every test_*.py
# except this test, plus the two no-argument standalone checkers.
# This test itself is now also in runner.SCRIPTS, so comparisons
# union SELF into the present set.
NON_TEST_STANDALONE = {"check_card_freshness.py", "publish_preflight.py"}


def present_standalone():
    found = set()
    for path in BASE.glob("*.py"):
        if path.name == SELF:
            continue
        if path.name.startswith("test_") or path.name in NON_TEST_STANDALONE:
            found.add(path.name)
    return found


def t_scripts_is_py_name_list():
    scripts = runner.SCRIPTS
    assert isinstance(scripts, list) and scripts, scripts
    assert all(isinstance(s, str) and s.endswith(".py") for s in scripts), scripts
    assert len(set(scripts)) == len(scripts), scripts


def t_listed_scripts_exist():
    missing = [s for s in runner.SCRIPTS if not (BASE / s).is_file()]
    assert missing == [], missing


def t_list_matches_present_standalone():
    present = present_standalone() | {SELF}
    assert set(runner.SCRIPTS) == present, (sorted(runner.SCRIPTS), sorted(present))


def t_includes_this_test():
    assert SELF in runner.SCRIPTS, runner.SCRIPTS


def t_excludes_self_test_and_check_real_checkout():
    assert "self_test.py" not in runner.SCRIPTS, runner.SCRIPTS
    assert "check_real_checkout.py" not in runner.SCRIPTS, runner.SCRIPTS


def t_missing_script_fails():
    name, code, tail = runner.run_one("no_such_standalone_script_xyz.py")
    assert code == 2, (name, code, tail)
    assert any("MISSING" in line for line in tail), tail


def t_unknown_script_rejected():
    code = runner.main(["no_such_standalone_script_xyz.py"])
    assert code == 2, code


TESTS = [t_scripts_is_py_name_list, t_listed_scripts_exist,
         t_list_matches_present_standalone, t_includes_this_test,
         t_excludes_self_test_and_check_real_checkout,
         t_missing_script_fails, t_unknown_script_rejected]


def main():
    failed = 0
    for t in TESTS:
        try:
            t()
            print("PASS " + t.__name__)
        except Exception as exc:
            failed += 1
            print("FAIL %s: %r" % (t.__name__, exc))
    print("test_run_standalone_checks: %d check(s), %d failed" % (len(TESTS), failed))
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
