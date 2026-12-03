#!/usr/bin/env python3
"""Fail if card/forum cite a stale self-test run (stdlib only).

Run from the tool folder: python3 check_card_freshness.py
Exit 0 only if DATASET_CARD.md and FORUM_POST_DRAFT.md both
contain the pinned commit, cite latest run 47035308974
(20 check(s), 0 failed), and cite no older run id.
Reads only the two documents in this folder. Publishes nothing.
"""
import re
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
PINNED = "43516abfa6ed578c3ff40f740b7279f3a0bd7823"
LATEST_RUN = "47035308974"
RUN_RE = re.compile(r"runs/(\d+)|\brun\s+(\d{8,})\b")


def run_ids(text):
    ids = []
    for m in RUN_RE.finditer(text or ""):
        ids.append(m.group(1) or m.group(2))
    return ids


def check_text(name, text):
    problems = []
    body = text or ""
    if PINNED not in body:
        problems.append("%s: omits pinned commit %s" % (name, PINNED))
    if LATEST_RUN not in body:
        problems.append("%s: does not cite latest run %s" % (name, LATEST_RUN))
    if "20 check(s)" not in body or "0 failed" not in body:
        problems.append("%s: missing '20 check(s)' / '0 failed'" % name)
    for rid in run_ids(body):
        if rid != LATEST_RUN and len(rid) == len(LATEST_RUN) and rid < LATEST_RUN:
            problems.append("%s: cites older run %s" % (name, rid))
        elif rid != LATEST_RUN and len(rid) == len(LATEST_RUN) and rid > LATEST_RUN:
            problems.append("%s: cites run %s newer than %s; update checker" % (name, rid, LATEST_RUN))
    return problems


def check_files(card_text, forum_text):
    return check_text("DATASET_CARD.md", card_text) + check_text("FORUM_POST_DRAFT.md", forum_text)


def main():
    card = (BASE / "DATASET_CARD.md").read_text(encoding="utf-8")
    forum = (BASE / "FORUM_POST_DRAFT.md").read_text(encoding="utf-8")
    problems = check_files(card, forum)
    for p in problems:
        print("STALE " + p)
    if not problems:
        print("fresh: card and forum draft cite run %s (20 check(s), 0 failed) at %s" % (LATEST_RUN, PINNED))
    return 0 if not problems else 1


if __name__ == "__main__":
    raise SystemExit(main())
