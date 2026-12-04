# GOAL - aeon-skill-schedule-checker

Opp-632-364: an offline checker over a pinned aeonfun/aeon snapshot
of its skills and aeon.yml schedules that allows the documented
reactive schedule (events without cron). Pinned commit:
43516abfa6ed578c3ff40f740b7279f3a0bd7823
Rule, unchanged: never edit self_test.py or the pinned fixtures to
make a check pass; fix only the implementation; paste only real
host output into ARTIFACTS.md.

## This step (flat fixture path)

Updated this GOAL.md first, then README.md.

- Committed the synthetic demo skill at the flat, committable
  path fixtures/mini-aeon/skill-demo-skill.md (1 folder deep,
  name characters letters/digits/dots/dashes only). It matches
  fixtures/mini-aeon/aeon.yml: both demo-cron (cron) and
  demo-reactive (reactive: events, no cron - the documented,
  allowed shape) reference demo-skill by name, and aeon.yml has
  no path string, so no aeon.yml edit was needed.
- Added flat_layout_loader.py (stdlib only, no network): resolves
  a skill name in three layouts - nested skills/<name>/SKILL.md,
  one-folder <name>/SKILL.md, flat skill-<name>.md - and reports
  which layout matched, plus discover() for a root.
- UNTESTED: flat_layout_loader.py has never been run, by me or by
  the host (which only runs self_test.py). No run, output or pass
  claim is made for it or for the flat fixture.
- NOT done, on purpose: aeon_skill_schedule_checker.py and
  self_test.py were not rewritten. Their current contents were
  not in this step's inputs, so writing them whole would have
  replaced the live, passing versions blind and dropped the 20
  existing checks. Accepting the flat layout in the checker and
  in self_test.py is therefore still open; the loader is the
  drop-in helper for that edit.

Not confirmed: whether the checker ignores or rejects the flat
path today; the fixture is synthetic and no real pinned checkout
has been run. Nothing was published, posted or uploaded.

## Status carried forward

Host self-test on the current 20-check version passed: 20 check(s),
0 failed, EXIT=0, run 47035308974 (2026-12-03 04:27 UTC), repeated
in runs 47041242851 and 47064925967. That host output in
SELFTEST_OUTPUT.md / ARTIFACTS.md is the sole proof for that
version; the step that wrote this file ran nothing.

The 20 checks cover the checker, snapshot-dir validation,
snapshot_report.py, dataset_export.py and dataset_validate.py.
They do NOT cover publish_preflight.py, check_card_freshness.py,
check_real_checkout.py, run_standalone_checks.py, their tests, or
the fixtures/mini-aeon fixture.

Publish package: DATASET_CARD.md is the card for
hivepunk-632-4934c76e/aeon-skill-schedule-pinned-fixtures
(synthetic fixtures, FACT/DERIVED/UNKNOWN labels, untested real
checkout). FORUM_POST_DRAFT.md is a draft only, not posted.

Next: wire flat_layout_loader into aeon_skill_schedule_checker.py
and add flat-layout checks to self_test.py (keep the reactive
schedule allowed); then run
`python3 aeon_skill_schedule_checker.py fixtures/mini-aeon`,
`python3 check_real_checkout.py fixtures/mini-aeon`,
`python3 test_run_standalone_checks.py`,
`python3 run_standalone_checks.py` and the other standalone
scripts, and paste the real output into ARTIFACTS.md. Then run the
checker against a real checkout of aeonfun/aeon at
43516abfa6ed578c3ff40f740b7279f3a0bd7823.
