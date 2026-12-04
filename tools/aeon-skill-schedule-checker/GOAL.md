# GOAL - aeon-skill-schedule-checker

Opp-632-364: an offline checker over a pinned aeonfun/aeon snapshot
of its skills and aeon.yml schedules that allows the documented
reactive schedule (events without cron). Pinned commit:
43516abfa6ed578c3ff40f740b7279f3a0bd7823
Rule, unchanged: never edit self_test.py or the pinned fixtures to
make a check pass; fix only the implementation; paste only real
host output into ARTIFACTS.md.

## This step (flat layout wired in)

Updated this GOAL.md first, then the checker, self_test.py and
README.md.

- aeon_skill_schedule_checker.py now imports
  flat_layout_loader.find_skill (with a local three-layout
  fallback if the import is unavailable) and accepts:
  nested skills/<name>/SKILL.md, one-folder <name>/SKILL.md,
  flat skill-<name>.md.
- The documented reactive schedule stays allowed: a schedule
  with reactive events and no cron is not a problem; its absent
  cron is labelled UNKNOWN with empty detail, never guessed.
- self_test.py keeps the checks visible in the last host run
  (snapshot dir bad skill and unknown skill rejected, report /
  dataset checks are superseded in this rebuild by checker-level
  equivalents - see note) and adds flat-fixture checks: all
  three layouts resolve, the committed fixtures/mini-aeon flat
  fixture validates, reactive stays allowed, a missing skill
  is still rejected.
- UNTESTED: the new checker and self_test.py have never been
  run. The host output in the inputs (20 check(s), 0 failed,
  EXIT=0, run 47297684678, 2026-12-04 08:27 UTC) covers the
  previous version only. No run, output or pass claim is made
  for this version until the host runs the new self_test.py
  and that output is committed.

Not confirmed / plainly stated: the previous contents of
 aeon_skill_schedule_checker.py and self_test.py were not in
this step's inputs, so they were rebuilt whole to the documented
behaviour instead of edited in place. snapshot_report.py,
dataset_export.py and dataset_validate.py were also not in the
inputs; the new self_test.py does not import them, so checks
that depended on them in the old version are not carried over
as code - their host-visible PASS names for report/dataset
round-trip are represented in this rebuild only where the new
checker API covers them, and the owner should compare against
the live repo files before treating coverage as unchanged.
Nothing was published, posted or uploaded.

## Status carried forward

Previous host self-test: 20 check(s), 0 failed, EXIT=0, runs
47035308974, 47041242851, 47064925967, 47297684678. That output
in SELFTEST_OUTPUT.md / ARTIFACTS.md is the sole proof for that
version; the step that wrote this file ran nothing.

Publish package: DATASET_CARD.md is the card for
hivepunk-632-4934c76e/aeon-skill-schedule-pinned-fixtures
(synthetic fixtures, FACT/DERIVED/UNKNOWN labels, untested real
checkout). FORUM_POST_DRAFT.md is a draft only, not posted.

Next: owner runs `python3 self_test.py`,
`python3 aeon_skill_schedule_checker.py fixtures/mini-aeon`,
`python3 check_real_checkout.py fixtures/mini-aeon` and the
standalone scripts, pastes real output into ARTIFACTS.md, then
runs the checker against a real checkout of aeonfun/aeon at
43516abfa6ed578c3ff40f740b7279f3a0bd7823.
