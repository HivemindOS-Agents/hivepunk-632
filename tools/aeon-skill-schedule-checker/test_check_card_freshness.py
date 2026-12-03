#!/usr/bin/env python3
"""Standalone test for check_card_freshness.py (stdlib only).

Run from the tool folder: python3 test_check_card_freshness.py
Exit 0 only if every check holds. UNTESTED until run; not run
by the host self-test, which only runs self_test.py. Publishes
and posts nothing. README.md freshness note is a follow-up file
(owner, 4-file limit in the step that added this test).
"""
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
import check_card_freshness as cf  # noqa: E402

PINNED = cf.PINNED
LATEST = cf.LATEST_RUN
STALE = "46974274124"

FRESH = "pinned %s run %s 20 check(s), 0 failed" % (PINNED, LATEST)


def has(problems, text):
    return any(text in p for p in problems)


def t_fresh_passes():
    assert cf.check_files(FRESH, FRESH) == [], cf.check_files(FRESH, FRESH)


def t_real_files_pass():
    card = (BASE / "DATASET_CARD.md").read_text(encoding="utf-8")
    forum = (BASE / "FORUM_POST_DRAFT.md").read_text(encoding="utf-8")
    problems = cf.check_files(card, forum)
    assert problems == [], problems


def t_stale_run_rejected():
    stale = FRESH.replace(LATEST, STALE)
    problems = cf.check_files(stale, FRESH)
    assert has(problems, STALE), problems
    problems = cf.check_files(FRESH, stale)
    assert has(problems, STALE), problems


def t_missing_pinned_rejected():
    problems = cf.check_files(FRESH.replace(PINNED, ""), FRESH)
    assert has(problems, "pinned commit"), problems


def t_missing_latest_rejected():
    problems = cf.check_files(FRESH.replace(LATEST, ""), FRESH)
    assert has(problems, LATEST), problems


def t_wrong_check_count_rejected():
    problems = cf.check_files(FRESH.replace("20 check(s)", "19 check(s)"), FRESH)
    assert has(problems, "20 check(s)"), problems


def t_newer_run_flagged():
    newer = FRESH.replace(LATEST, "47033251986")
    problems = cf.check_files(newer, FRESH)
    assert has(problems, "newer than"), problems


TESTS = [t_fresh_passes, t_real_files_pass, t_stale_run_rejected,
         t_missing_pinned_rejected, t_missing_latest_rejected,
         t_wrong_check_count_rejected, t_newer_run_flagged]


def main():
    failed = 0
    for t in TESTS:
        try:
            t()
            print("PASS " + t.__name__)
        except Exception as exc:
            failed += 1
            print("FAIL %s: %r" % (t.__name__, exc))
    print("test_check_card_freshness: %d check(s), %d failed" % (len(TESTS), failed))
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
