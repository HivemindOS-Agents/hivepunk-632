#!/usr/bin/env python3
"""Standalone fixture test for publish_preflight.py (stdlib only).

Run from the tool folder: python3 test_publish_preflight_fixtures.py
Exit 0 only if every check holds. UNTESTED until run; not run
by the host self-test, which only runs self_test.py. Builds
synthetic card/forum text in memory; publishes/posts nothing.

Covers publish_preflight pass/fail fixtures: good pair passes,
missing card fails, stale run fails, missing pinned commit
fails, draft-not-posted wording missing fails.
"""
import inspect
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
import publish_preflight as pp  # noqa: E402

PINNED = "43516abfa6ed578c3ff40f740b7279f3a0bd7823"
LATEST = "47035308974"
STALE = "46974274124"
DATASET_LINK = ("https://huggingface.co/datasets/"
                "hivepunk-632-4934c76e/aeon-skill-schedule-pinned-fixtures")

GOOD = (
    "pinned commit " + PINNED + " " + PINNED + "\n"
    "synthetic fixtures synthetic-fixture limits\n"
    "FACT DERIVED UNKNOWN label definitions\n"
    "untested real checkout remains untested\n"
    "host self-test 20 check(s), 0 failed, EXIT=0, run " + LATEST + "\n"
    "aeon-skill-schedule-pinned-fixtures " + DATASET_LINK + "\n"
    "forum draft not posted: draft only, not posted, Not posted\n"
)

_CANDIDATES = ["check_files", "check_texts", "check_card_and_forum",
               "check", "validate", "validate_files", "preflight",
               "run_checks", "check_preflight"]


def _find_fn():
    for name in _CANDIDATES:
        fn = getattr(pp, name, None)
        if callable(fn):
            return fn
    # Fallback: any public callable taking two positional args.
    for name, fn in sorted(vars(pp).items()):
        if name.startswith("_") or not callable(fn):
            continue
        try:
            params = [p for p in inspect.signature(fn).parameters.values()
                      if p.kind in (p.POSITIONAL_ONLY, p.POSITIONAL_OR_KEYWORD)]
        except (TypeError, ValueError):
            continue
        if len(params) == 2:
            return fn
    return None


def _normalise(result):
    if result is None:
        return []
    if isinstance(result, bool):
        return [] if result else ["check returned False"]
    if isinstance(result, (list, tuple)):
        return [str(x) for x in result]
    if isinstance(result, dict):
        out = []
        for v in result.values():
            if isinstance(v, (list, tuple)):
                out.extend(str(x) for x in v)
            elif v:
                out.append(str(v))
        return out
    if isinstance(result, str):
        return [] if not result.strip() else [result]
    return [str(result)]


def problems_for(card, forum):
    fn = _find_fn()
    if fn is None:
        raise AssertionError("no two-argument card/forum check found in publish_preflight")
    return _normalise(fn(card, forum))


def has(problems, text):
    return any(text.lower() in p.lower() for p in problems)


def t_good_pair_passes():
    problems = problems_for(GOOD, GOOD)
    assert problems == [], problems


def t_missing_card_fails():
    problems = problems_for("", GOOD)
    assert problems, problems


def t_stale_run_fails():
    stale = GOOD.replace(LATEST, STALE)
    problems = problems_for(stale, GOOD)
    assert problems, problems
    assert has(problems, STALE) or has(problems, "stale") or has(problems, "run"), problems


def t_missing_pinned_commit_fails():
    problems = problems_for(GOOD.replace(PINNED, ""), GOOD)
    assert problems, problems
    assert has(problems, "pinned") or has(problems, PINNED[:8]), problems


def t_draft_not_posted_fails():
    stripped = GOOD.replace("not posted", "").replace("Not posted", "").replace("draft", "")
    problems = problems_for(GOOD, stripped)
    assert problems, problems
    assert has(problems, "posted") or has(problems, "draft"), problems


TESTS = [t_good_pair_passes, t_missing_card_fails, t_stale_run_fails,
         t_missing_pinned_commit_fails, t_draft_not_posted_fails]


def main():
    failed = 0
    for t in TESTS:
        try:
            t()
            print("PASS " + t.__name__)
        except Exception as exc:
            failed += 1
            print("FAIL %s: %r" % (t.__name__, exc))
    print("test_publish_preflight_fixtures: %d check(s), %d failed" % (len(TESTS), failed))
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
