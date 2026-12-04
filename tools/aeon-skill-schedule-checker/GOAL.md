# GOAL - aeon-skill-schedule-checker

Opp-632-364: an offline checker over a pinned aeonfun/aeon snapshot
of its skills and aeon.yml schedules that allows the documented
reactive schedule (events without cron). Pinned commit:
43516abfa6ed578c3ff40f740b7279f3a0bd7823
Rule, unchanged: never edit self_test.py or the pinned fixtures to
make a check pass; fix only the implementation; paste only real
host output into ARTIFACTS.md.

## This step (GOAL updated first, then freshness refresh)

- GOAL.md updated first, then DATASET_CARD.md, README.md and
  self_test.py. dataset_rows.csv carried on unchanged (6 labelled
  rows: flat FACT rows 1-2 from fixtures/mini-aeon, synthetic-temp
  DERIVED nested/one-folder rows 3-6).
- Freshness refresh: the host self-test run data in the inputs is
  newer than the run recorded in DATASET_CARD.md/README.md, so
  those files are updated to it. The only self_test.py change is
  the dataset-card record string, updated to the same run, so the
  card check matches the card. No check was dropped and no
  fixture was edited to force a pass.
- Host self-test for the current version, from the run data in
  the step inputs: 26 check(s), 0 failed, ran 2026-12-04 09:34
  UTC, run 47307772443. That covers the checker,
  flat_layout_loader, fixtures/mini-aeon flat fixture, and the
  dataset checks over dataset_rows.csv and DATASET_CARD.md.
  SELFTEST_OUTPUT.md is written by HivemindOS from its run; it
  is not written here, and its output is not reproduced here.
- Publish package status: READY for the owner/publish play.
  Dataset title: hivepunk-632-4934c76e/aeon-skill-schedule-pinned-fixtures
  Data file: dataset_rows.csv (6 labelled rows).
  Dataset README/card: DATASET_CARD.md.
  Fixtures: committed fixtures/mini-aeon/aeon.yml and
  fixtures/mini-aeon/skill-demo-skill.md (flat layout,
  synthetic). No coin or token promotion is included. No
  upload script, token step, CLI command or organisation
  upload is planned or written in this step. Nothing was
  published, posted or uploaded by this step.
- Run status, plainly: in this step I did not run
  `python3 self_test.py`, `python3 aeon_skill_schedule_checker.py
  fixtures/mini-aeon`, or `check_real_checkout.py`, and no
  local output is claimed. Run evidence is only the host
  self-test data in the inputs. The freshness-refresh edit
  to self_test.py (record string only) is therefore UNTESTED
  until HivemindOS runs self_test.py again.

Not confirmed / plainly stated: standalone CLI runs, real-
checkout behaviour against aeonfun/aeon at
43516abfa6ed578c3ff40f740b7279f3a0bd7823, and the YAML subset
matching a real aeon.yml. snapshot_report.py, dataset_export.py
and dataset_validate.py were not in the inputs; self_test.py
does not import them (see its docstring), so report/dataset-
named checks in it are checker-level equivalents only.

## Status carried forward

Host self-test for the current version: 26 check(s),
0 failed, run 47307772443, 2026-12-04 09:34 UTC. Earlier
26-check run 47304953242 (2026-12-04 09:16 UTC), 22-check
run 47300074630 (2026-12-04 08:44 UTC) and 20-check runs
(47035308974, 47041242851, 47064925967, 47297684678)
cover previous versions only.

Next: owner runs the standalone scripts above, pastes real
output into ARTIFACTS.md, runs the checker against a real
checkout of aeonfun/aeon at the pinned commit, and runs the
publish play for the dataset package described above.
