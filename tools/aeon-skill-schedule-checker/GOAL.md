# GOAL - aeon-skill-schedule-checker

Opp-632-364: an offline checker over a pinned aeonfun/aeon snapshot
of its skills and aeon.yml schedules that allows the documented
reactive schedule (events without cron). Pinned commit:
43516abfa6ed578c3ff40f740b7279f3a0bd7823
Rule, unchanged: never edit self_test.py or the pinned fixtures to
make a check pass; fix only the implementation; paste only real
host output into ARTIFACTS.md.

## This step (GOAL updated first, then add runner)

- GOAL.md updated first, then added run_standalone_checks.py,
  updated README.md and added ARTIFACTS.md. self_test.py,
  DATASET_CARD.md, dataset_rows.csv, make_dataset_rows.py and
  the fixtures carried on unchanged.
- Host self-test for the current version, from the run data in
  the step inputs: 27 check(s), 0 failed, ran 2026-12-04
  10:23 UTC, run 47315461511. Includes
  PASS dataset_rows_regenerated_match_committed. SELFTEST_OUTPUT.md
  is written by HivemindOS from its own self_test run, and by
  run_standalone_checks.py when the owner runs it; it is not
  written or reproduced here.
- New run_standalone_checks.py: stdlib only, offline, run from
  this folder with `python3 run_standalone_checks.py`. It runs
  self_test.py, aeon_skill_schedule_checker.py on
  fixtures/mini-aeon, and make_dataset_rows.py --check as
  subprocesses, captures their real stdout/stderr and exit
  codes, writes them to SELFTEST_OUTPUT.md, prints a summary,
  and exits 1 if any run fails. It edits no code, fixture or
  CSV, and it publishes, posts and uploads nothing.
- Run status, plainly: in this step I ran nothing locally, so
  run_standalone_checks.py and standalone CLI runs are
  UNTESTED until the owner/host runs them. If any run fails
  when it is run, it is marked UNTESTED/FAILED in its own
  SELFTEST_OUTPUT.md output and must not be claimed as passing.
- All 27 self_test checks retained; no check dropped, no
  fixture edited to force a pass.
- Publish package status: unchanged. Dataset title:
  hivepunk-632-4934c76e/aeon-skill-schedule-pinned-fixtures
  Data: dataset_rows.csv (6 labelled rows). Card: DATASET_CARD.md.
  Fixtures: fixtures/mini-aeon/aeon.yml and
  fixtures/mini-aeon/skill-demo-skill.md. Nothing was published,
  posted or uploaded.

Not confirmed / plainly stated: standalone runs of self_test.py,
run_standalone_checks.py, make_dataset_rows.py, the checker, the
loader and any real-checkout script; SELFTEST_OUTPUT.md content
produced by the new runner; real-checkout behaviour against
43516abfa6ed578c3ff40f740b7279f3a0bd7823; YAML subset matching.

## Status carried forward

Host self-test: 27 check(s), 0 failed, run 47315461511,
2026-12-04 10:23 UTC. Earlier: 27-check run 47312873413
(2026-12-04 10:07 UTC), 26-check runs 47310306515, 47307772443,
47304953242, 22-check run 47300074630 cover previous versions.

Next: owner runs `python3 run_standalone_checks.py`, inspects
SELFTEST_OUTPUT.md, pastes real output into ARTIFACTS.md, runs
the checker against a real checkout at the pinned commit, and
runs the publish play for the dataset package above.
