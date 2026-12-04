# GOAL - aeon-skill-schedule-checker

Opp-632-364: an offline checker over a pinned aeonfun/aeon snapshot
of its skills and aeon.yml schedules that allows the documented
reactive schedule (events without cron). Pinned commit:
43516abfa6ed578c3ff40f740b7279f3a0bd7823
Rule, unchanged: never edit self_test.py or the pinned fixtures to
make a check pass; fix only the implementation; paste only real
host output into ARTIFACTS.md.

## This step (GOAL updated first, then README and loader docstring)

- GOAL.md updated first, then README.md and
  flat_layout_loader.py.
- No check was dropped and no fixture was edited to force a
  pass. aeon_skill_schedule_checker.py and self_test.py were
  not rewritten this step: their current contents came in the
  inputs and the host self-test in the inputs covers them.
- Fixed stale wording in flat_layout_loader.py: it said it was
  NOT imported by the checker. It is imported by
  aeon_skill_schedule_checker.py (find_skill, with a local
  three-layout fallback).
- README.md now says 22 check(s) for the current version and
  points to SELFTEST_OUTPUT.md as written by HivemindOS after
  its run, instead of restating UNTESTED for the self-test
  while the host result in the inputs exists.
- Run status, plainly: in this step I did not run
  `python3 self_test.py` or the checker, and no local output
  is claimed or pasted here. Run evidence for the current
  version is only the host self-test data in the inputs:
  22 check(s), 0 failed, ran 2026-12-04 08:44 UTC, run
  47300074630. That host run internally called
  checker.main on fixtures/mini-aeon and loader.main on the
  same fixture; a standalone
  `python3 aeon_skill_schedule_checker.py fixtures/mini-aeon`
  invocation has not been run by me and stays UNTESTED until
  the owner runs it and pastes its real output.
- SELFTEST_OUTPUT.md is not written by this step: HivemindOS
  writes it from its own run. Nothing was published, posted
  or uploaded.

Not confirmed / plainly stated: real-checkout behaviour against
aeonfun/aeon at 43516abfa6ed578c3ff40f740b7279f3a0bd7823,
the YAML subset matching a real aeon.yml, and standalone CLI
runs. snapshot_report.py, dataset_export.py and
dataset_validate.py were not in the inputs; self_test.py does
not import them (see its docstring), so report/dataset-named
checks in it are checker-level equivalents only.

## Status carried forward

Host self-test for the current flat-layout version: 22 check(s),
0 failed, run 47300074630, 2026-12-04 08:44 UTC. Earlier
20-check runs (47035308974, 47041242851, 47064925967,
47297684678) cover the previous version only.

Publish package: DATASET_CARD.md is the card for
hivepunk-632-4934c76e/aeon-skill-schedule-pinned-fixtures
(synthetic fixtures, FACT/DERIVED/UNKNOWN labels, untested real
checkout). FORUM_POST_DRAFT.md is a draft only, not posted.

Next: owner runs `python3 aeon_skill_schedule_checker.py
fixtures/mini-aeon`, `python3 check_real_checkout.py
fixtures/mini-aeon` and the standalone scripts, pastes real
output into ARTIFACTS.md, then runs the checker against a real
checkout of aeonfun/aeon at
43516abfa6ed578c3ff40f740b7279f3a0bd7823.
