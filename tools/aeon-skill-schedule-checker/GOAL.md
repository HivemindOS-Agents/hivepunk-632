# GOAL - aeon-skill-schedule-checker

Opp-632-364: an offline checker over a pinned aeonfun/aeon snapshot
of its skills and aeon.yml schedules that allows the documented
reactive schedule (events without cron). Pinned commit:
43516abfa6ed578c3ff40f740b7279f3a0bd7823
Rule, unchanged: never edit self_test.py or the pinned fixtures to
make a check pass; fix only the implementation; paste only real
host output into ARTIFACTS.md.

## This step (GOAL updated first, then verify/record)

- GOAL.md updated first, then DATASET_CARD.md, self_test.py
  (record string only) and README.md.
  dataset_rows.csv, make_dataset_rows.py and the fixtures
  carried on unchanged.
- Host self-test for the current version, from the run data
  in the step inputs: 27 check(s), 0 failed, ran 2026-12-04
  10:07 UTC, run 47312873413. Output includes
  PASS dataset_rows_regenerated_match_committed, so the
  generator reproduces the committed dataset_rows.csv
  exactly. SELFTEST_OUTPUT.md is written by HivemindOS from
  its run; it is not written here, and its output is not
  reproduced here.
- Run status, plainly: in this step I did not run
  `python3 self_test.py`, `python3 make_dataset_rows.py`
  (standalone or --check), or the checker CLI, and no local
  output is claimed. The standalone runs are therefore
  UNTESTED until the owner runs them. The host run imported
  make_dataset_rows from self_test.py; that is not a
  standalone generator run.
- DATASET_CARD.md and self_test.py updated together: the
  card record and the self-test string now read
  27 check(s), 0 failed, run 47312873413 (was 26 check(s),
  run 47307772443). All 27 checks retained, none dropped.
- Publish package status: unchanged except the record.
  Dataset title: hivepunk-632-4934c76e/aeon-skill-schedule-pinned-fixtures
  Data file: dataset_rows.csv (6 labelled rows).
  Dataset README/card: DATASET_CARD.md.
  Fixtures: committed fixtures/mini-aeon/aeon.yml and
  fixtures/mini-aeon/skill-demo-skill.md. No coin or token
  promotion is included. No upload script, token step, CLI
  command or organisation upload is planned or written in
  this step. Nothing was published, posted or uploaded.

Not confirmed / plainly stated: standalone CLI runs of
self_test.py, make_dataset_rows.py, the checker, the loader
and any real-checkout script; real-checkout behaviour
against aeonfun/aeon at
43516abfa6ed578c3ff40f740b7279f3a0bd7823; and the YAML subset
matching a real aeon.yml.

## Status carried forward

Host self-test for the current version: 27 check(s),
0 failed, run 47312873413, 2026-12-04 10:07 UTC, including
dataset_rows_regenerated_match_committed. Earlier runs:
26-check runs 47310306515 (2026-12-04 09:51 UTC),
47307772443 (2026-12-04 09:34 UTC) and 47304953242
(2026-12-04 09:16 UTC), 22-check run 47300074630
(2026-12-04 08:44 UTC) cover previous versions only.

Next: owner runs `python3 self_test.py` and
`python3 make_dataset_rows.py --check` standalone, runs
the checker against a real checkout at the pinned commit,
pastes real output into ARTIFACTS.md, and runs the publish
play for the dataset package described above.
