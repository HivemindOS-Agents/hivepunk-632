#!/usr/bin/env python3
"""Standalone test for check_real_checkout.py (stdlib only).

Run from the tool folder: python3 test_check_real_checkout.py
Exit 0 only if every check holds. UNTESTED until run; not run
by the host self-test, which only runs self_test.py. Uses only
temp-dir fixtures; publishes and posts nothing.
"""
import sys
import tempfile
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
import check_real_checkout as crc  # noqa: E402

PINNED = crc.PINNED  # 43516abfa6ed578c3ff40f740b7279f3a0bd7823
WRONG = PINNED[:-1] + ("0" if PINNED[-1] != "0" else "1")


def has(problems, text):
    return any(text in p for p in problems)


def make_checkout(tmp, head=PINNED, skills=True, aeon_yml=True, git=True):
    root = Path(tmp)
    if git:
        git_dir = root / ".git"
        git_dir.mkdir()
        if head is not None:
            (git_dir / "HEAD").write_text(head + "\n", encoding="utf-8")
    if skills:
        (root / "skills").mkdir()
    if aeon_yml:
        (root / "aeon.yml").write_text("schedules: []\n", encoding="utf-8")
    return str(root)


def t_missing_path_fails():
    problems = crc.check_checkout(str(BASE / "no-such-checkout-here"))
    assert has(problems, "does not exist"), problems


def t_empty_checkout_fails():
    with tempfile.TemporaryDirectory() as tmp:
        problems = crc.check_checkout(make_checkout(tmp, git=False, skills=False, aeon_yml=False))
        assert has(problems, ".git"), problems
        assert has(problems, "skills/"), problems
        assert has(problems, "aeon.yml"), problems


def t_pinned_commit_passes():
    with tempfile.TemporaryDirectory() as tmp:
        problems = crc.check_checkout(make_checkout(tmp))
        assert problems == [], problems


def t_wrong_commit_fails():
    with tempfile.TemporaryDirectory() as tmp:
        problems = crc.check_checkout(make_checkout(tmp, head=WRONG))
        assert has(problems, "pinned"), problems


def t_missing_skills_fails():
    with tempfile.TemporaryDirectory() as tmp:
        problems = crc.check_checkout(make_checkout(tmp, skills=False))
        assert has(problems, "skills/"), problems


def t_missing_aeon_yml_fails():
    with tempfile.TemporaryDirectory() as tmp:
        problems = crc.check_checkout(make_checkout(tmp, aeon_yml=False))
        assert has(problems, "aeon.yml"), problems


def t_missing_or_empty_head_fails():
    with tempfile.TemporaryDirectory() as tmp:
        problems = crc.check_checkout(make_checkout(tmp, head=None))
        assert has(problems, "HEAD"), problems
    with tempfile.TemporaryDirectory() as tmp:
        problems = crc.check_checkout(make_checkout(tmp, head=""))
        assert problems, problems


TESTS = [t_missing_path_fails, t_empty_checkout_fails,
         t_pinned_commit_passes, t_wrong_commit_fails,
         t_missing_skills_fails, t_missing_aeon_yml_fails,
         t_missing_or_empty_head_fails]


def main():
    failed = 0
    for t in TESTS:
        try:
            t()
            print("PASS " + t.__name__)
        except Exception as exc:
            failed += 1
            print("FAIL %s: %r" % (t.__name__, exc))
    print("test_check_real_checkout: %d check(s), %d failed" % (len(TESTS), failed))
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
