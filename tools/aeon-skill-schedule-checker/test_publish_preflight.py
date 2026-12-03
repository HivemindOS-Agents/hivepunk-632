#!/usr/bin/env python3
"""Standalone test for publish_preflight.py (stdlib only, no network).

Run from the tool folder: python3 test_publish_preflight.py
Exit 0 only if every check holds. Not run by the host self-test,
which only runs self_test.py. Publishes and posts nothing.
"""
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
import aeon_skill_schedule_checker as chk  # noqa: E402
import dataset_export as dex  # noqa: E402
import publish_preflight as pf  # noqa: E402

PINNED = "43516abfa6ed578c3ff40f740b7279f3a0bd7823"


def has(problems, text):
    return any(text in p for p in problems)


def load():
    rows, build_problems = dex.build_dataset()
    card = (BASE / "DATASET_CARD.md").read_text(encoding="utf-8")
    forum = (BASE / "FORUM_POST_DRAFT.md").read_text(encoding="utf-8")
    return rows, build_problems, card, forum


def copy_rows(rows):
    return [dict(r) for r in rows]


def t_pinned_constant():
    assert chk.PINNED_COMMIT == PINNED, chk.PINNED_COMMIT


def t_good_inputs_ready():
    rows, bp, card, forum = load()
    assert not bp, bp
    labels = {r["label"] for r in rows}
    assert labels == {"FACT", "DERIVED", "UNKNOWN"}, labels
    problems = pf.check_preflight(rows, card, forum)
    assert problems == [], problems


def t_tampered_row_commit_rejected():
    rows, _, card, forum = load()
    bad = copy_rows(rows)
    last = PINNED[-1]
    bad[0]["pinned_commit"] = PINNED[:-1] + ("0" if last != "0" else "1")
    problems = pf.check_preflight(bad, card, forum)
    assert has(problems, "pinned_commit"), problems


def t_tampered_card_commit_rejected():
    rows, _, card, forum = load()
    last = PINNED[-1]
    fake = PINNED[:-1] + ("0" if last != "0" else "1")
    problems = pf.check_preflight(rows, card.replace(PINNED, fake), forum)
    assert has(problems, PINNED), problems


def t_missing_label_in_card_rejected():
    rows, _, card, forum = load()
    for label in ("FACT", "DERIVED", "UNKNOWN"):
        problems = pf.check_preflight(rows, card.replace(label, ""), forum)
        assert has(problems, repr(label)), (label, problems)


def t_blank_row_label_rejected():
    rows, _, card, forum = load()
    bad = copy_rows(rows)
    bad[0]["label"] = ""
    problems = pf.check_preflight(bad, card, forum)
    assert has(problems, "label"), problems


def t_unknown_with_detail_rejected():
    rows, _, card, forum = load()
    bad = copy_rows(rows)
    idx = [i for i, r in enumerate(bad) if r["label"] == "UNKNOWN"]
    assert idx, "fixtures should carry an UNKNOWN row"
    bad[idx[0]]["detail"] = "guessed"
    problems = pf.check_preflight(bad, card, forum)
    assert has(problems, "UNKNOWN detail"), problems


def t_card_wording_rejected():
    rows, _, card, forum = load()
    for need in ("synthetic", "untested", "0 failed"):
        problems = pf.check_preflight(rows, card.replace(need, ""), forum)
        assert has(problems, repr(need)), (need, problems)


def t_forum_link_and_status_rejected():
    rows, _, card, forum = load()
    p1 = pf.check_preflight(rows, card, forum.replace("huggingface.co/datasets/", ""))
    assert has(p1, "huggingface.co/datasets/"), p1
    p2 = pf.check_preflight(rows, card, forum.replace("posted", "").replace("Posted", ""))
    assert has(p2, "posted"), p2


def t_empty_inputs_rejected():
    problems = pf.check_preflight([], "", "")
    assert has(problems, "no rows"), problems
    assert has(problems, "card missing") and has(problems, "forum draft missing"), problems


TESTS = [
    t_pinned_constant,
    t_good_inputs_ready,
    t_tampered_row_commit_rejected,
    t_tampered_card_commit_rejected,
    t_missing_label_in_card_rejected,
    t_blank_row_label_rejected,
    t_unknown_with_detail_rejected,
    t_card_wording_rejected,
    t_forum_link_and_status_rejected,
    t_empty_inputs_rejected,
]


def main():
    failed = 0
    for t in TESTS:
        try:
            t()
            print("PASS " + t.__name__)
        except Exception as exc:  # AssertionError or I/O error
            failed += 1
            print("FAIL %s: %r" % (t.__name__, exc))
    print("test_publish_preflight: %d check(s), %d failed" % (len(TESTS), failed))
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
