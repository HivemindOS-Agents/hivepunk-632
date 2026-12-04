# GOAL - aeon-skill-schedule-checker

Opp-632-364: an offline checker over a pinned aeonfun/aeon snapshot
of its skills and aeon.yml schedules that allows the documented
reactive schedule (events without cron). Pinned commit:
43516abfa6ed578c3ff40f740b7279f3a0bd7823
Rule, unchanged: never edit self_test.py or the pinned fixtures to
make a check pass; fix only the implementation; paste only real
host output into ARTIFACTS.md.

## This step (GOAL updated first, then add EXAMPLES.md)

- GOAL.md updated first, then added EXAMPLES.md, added 2
  self-test checks, updated README.md. self_test.py retained
  all 27 existing checks, none dropped; 29 checks total.
  DATASET_CARD.md, dataset_rows.csv, make_dataset_rows.py,
  run_standalone_checks.py, checker, loader and fixtures
  carried on unchanged.
- Host self-test for the previous version, from run data in
  step inputs: 27 check(s), 0 failed, ran 2026-12-04 10:40
  UTC, run 47318017578. Includes PASS
  dataset_rows_regenerated_match_committed. SELFTEST_OUTPUT.md
  is written by HivemindOS from its own run; not written or
  reproduced here.
- EXAMPLES.md: three worked checker examples on the pinned
  fixtures. (1) flat: committed fixtures/mini-aeon/aeon.yml +
  skill-demo-skill.md, checker OK, demo-cron cron FACT
  '0 9 * * *', demo-reactive reactive allowed, cron UNKNOWN
  with empty detail. (2) nested and (3) one-folder: same
  schedules/skill in skills/demo-skill/SKILL.md and
  demo-skill/SKILL.md, synthetic temp fixtures as built by
  self_test.make_root, same FACT/UNKNOWN results, labelled
  DERIVED. Every example states pinned commit, labels, and
  that standalone runs are UNTESTED.
- New self-test checks: examples_file_matches_checker (reads
  EXAMPLES.md, runs checker on committed flat fixture and on
  temp nested/one-folder fixtures, asserts layout/cron_label/
  reactive match the examples) and
  examples_labelled_no_promotion_unttested (labels, pinned
  commit, reactive-allowed, UNTESTED, no banned promotion
  wording).
- Run status, plainly: in this step I ran nothing locally, so
  EXAMPLES.md contents as executed, the 29-check self_test,
  and standalone CLI runs are UNTESTED until the owner/host
  runs them and real output is committed. If any run fails
  it must be marked UNTESTED/FAILED, not claimed as passing.
- Publish package status: unchanged. Dataset title:
  hivepunk-632-4934c76e/aeon-skill-schedule-pinned-fixtures
  Data: dataset_rows.csv (6 labelled rows). Card:
  DATASET_CARD.md. Fixtures: fixtures/mini-aeon/aeon.yml and
  fixtures/mini-aeon/skill-demo-skill.md. Nothing was
  published, posted or uploaded.

Not confirmed / plainly stated: standalone runs of self_test.py,
run_standalone_checks.py, make_dataset_rows.py, the checker,
the loader and any real-checkout script; EXAMPLES.md worked
outputs as executed; real-checkout behaviour against
43516abfa6ed578c3ff40f740b7279f3a0bd7823; YAML subset matching.

## Status carried forward

Host self-test: 27 check(s), 0 failed, run 47318017578,
2026-12-04 10:40 UTC. Earlier: 27-check runs 47315461511,
47312873413, 26-check runs 47310306515, 47307772443,
47304953242, 22-check run 47300074630 cover previous versions.

Next: owner lets HivemindOS run the 29-check self_test,
inspects EXAMPLES.md against real checker output, pastes real
output into ARTIFACTS.md, runs the checker against a real
checkout at the pinned commit, and runs the publish play for
the dataset package above.
