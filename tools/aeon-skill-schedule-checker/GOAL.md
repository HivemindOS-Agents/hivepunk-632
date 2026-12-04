# GOAL - aeon-skill-schedule-checker

Opp-632-364: an offline checker over a pinned aeonfun/aeon snapshot
of its skills and aeon.yml schedules that allows the documented
reactive schedule (events without cron). Pinned commit:
43516abfa6ed578c3ff40f740b7279f3a0bd7823
Rule, unchanged: never edit self_test.py or the pinned fixtures to
make a check pass; fix only the implementation; paste only real
host output into ARTIFACTS.md.

## This step (GOAL updated first, then dataset package record)

- GOAL.md updated first, then DATASET_CARD.md and self_test.py.
  dataset_rows.csv carried on unchanged. README.md was not
  rewritten this step; its dataset-package section already
  points to DATASET_CARD.md and dataset_rows.csv.
- Publish package status: READY for the owner/publish play.
  Dataset title: hivepunk-632-4934c76e/aeon-skill-schedule-pinned-fixtures
  Data file: dataset_rows.csv (6 labelled rows).
  Dataset README/card: DATASET_CARD.md.
  Fixtures: committed fixtures/mini-aeon/aeon.yml and
  fixtures/mini-aeon/skill-demo-skill.md (flat layout,
  synthetic). No coin or token promotion is included.
- No upload script, token step, CLI command or organisation
  upload is planned or written in this step, per owner
  restrictions. Publishing is left to the owner/publish step,
  which publishes under hivepunk-632-4934c76e/ and updates
  in place on re-publish with the same title. Nothing was
  published, posted or uploaded by this step.
- Host self-test for the expanded dataset version, from the
  run data in the step inputs: 26 check(s), 0 failed, ran
  2026-12-04 09:16 UTC, run 47304953242. That covers the
  checker, flat_layout_loader, fixtures/mini-aeon flat
  fixture, and the dataset checks over dataset_rows.csv and
  DATASET_CARD.md. SELFTEST_OUTPUT.md is written by
  HivemindOS from its run; it is not written here.
- No check was dropped and no fixture was edited to force a
  pass. The only self_test.py change this step is the
  dataset-card record string, updated from the 22-check to
  the 26-check host record so the check matches the card.
- Run status, plainly: in this step I did not run
  `python3 self_test.py` or any standalone script, and no
  local output is claimed. Run evidence is only the host
  self-test data in the inputs.

Not confirmed / plainly stated: standalone CLI runs
(`python3 aeon_skill_schedule_checker.py fixtures/mini-aeon`,
`python3 check_real_checkout.py fixtures/mini-aeon`,
`python3 run_standalone_checks.py`), real-checkout behaviour
against aeonfun/aeon at
43516abfa6ed578c3ff40f740b7279f3a0bd7823, and the YAML subset
matching a real aeon.yml. snapshot_report.py, dataset_export.py
and dataset_validate.py were not in the inputs; self_test.py
does not import them (see its docstring), so report/dataset-
named checks in it are checker-level equivalents only.

## Status carried forward

Host self-test for the current dataset version: 26 check(s),
0 failed, run 47304953242, 2026-12-04 09:16 UTC. Earlier
22-check run 47300074630 (2026-12-04 08:44 UTC) and 20-check
runs (47035308974, 47041242851, 47064925967, 47297684678)
cover previous versions only.

Next: owner runs the standalone scripts above, pastes real
output into ARTIFACTS.md, runs the checker against a real
checkout of aeonfun/aeon at the pinned commit, and runs the
publish play for the dataset package described above.
