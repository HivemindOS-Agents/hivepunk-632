# GOAL - aeon-skill-schedule-checker

Opp-632-364: an offline checker over a pinned aeonfun/aeon snapshot
of its skills and aeon.yml schedules that allows the documented
reactive schedule (events without cron). Pinned commit:
43516abfa6ed578c3ff40f740b7279f3a0bd7823
Rule, unchanged: never edit self_test.py or the pinned fixtures to
make a check pass; fix only the implementation; paste only real
host output into ARTIFACTS.md.

## This step (GOAL updated first, then generator)

- GOAL.md updated first, then make_dataset_rows.py (new),
  self_test.py (one check added) and README.md.
  dataset_rows.csv and DATASET_CARD.md carried on unchanged.
- make_dataset_rows.py: stdlib only, offline, publishes/posts
  nothing. It generates dataset_rows.csv from
  fixtures/mini-aeon/aeon.yml and
  fixtures/mini-aeon/skill-demo-skill.md plus the pinned commit
  43516abfa6ed578c3ff40f740b7279f3a0bd7823. It keeps
  FACT/DERIVED/UNKNOWN labels, covers the three layouts
  (flat FACT rows from the committed fixture, DERIVED nested
  and one-folder rows from the same schedules), applies the
  reactive-allowed rule (reactive schedule: cron UNKNOWN,
  empty cron, checker_status OK), and contains no coin/token
  content. Run: python3 make_dataset_rows.py
  [--output PATH] [--check].
- self_test.py: all 26 existing checks retained, plus
  t_dataset_rows_regenerated_match_committed, which imports
  make_dataset_rows.generate_rows() and compares the result
  with the committed dataset_rows.csv. Total is now 27 checks.
- Host self-test for the previous version, from the run data
  in the step inputs: 26 check(s), 0 failed, ran 2026-12-04
  09:51 UTC, run 47310306515. That covers the checker,
  flat_layout_loader, fixtures/mini-aeon flat fixture, and
  the dataset checks over dataset_rows.csv and
  DATASET_CARD.md. SELFTEST_OUTPUT.md is written by
  HivemindOS from its run; it is not written here, and its
  output is not reproduced here.
- Run status, plainly: in this step I did not run
  `python3 self_test.py`, `python3 make_dataset_rows.py`, or
  the checker CLI, and no local output is claimed. The new
  generator and the 27-check self_test are therefore
  UNTESTED until HivemindOS runs self_test.py. The committed
  dataset_rows.csv is unchanged by this step, so the new
  regeneration check is expected to match it only if the
  generator reproduces the committed rows exactly; that is
  precisely what the host run must confirm.
- Publish package status: unchanged from the previous step.
  Dataset title: hivepunk-632-4934c76e/aeon-skill-schedule-pinned-fixtures
  Data file: dataset_rows.csv (6 labelled rows).
  Dataset README/card: DATASET_CARD.md.
  Fixtures: committed fixtures/mini-aeon/aeon.yml and
  fixtures/mini-aeon/skill-demo-skill.md. No coin or token
  promotion is included. No upload script, token step, CLI
  command or organisation upload is planned or written in
  this step. Nothing was published, posted or uploaded.

Not confirmed / plainly stated: standalone CLI runs, the new
make_dataset_rows.py, real-checkout behaviour against
aeonfun/aeon at 43516abfa6ed578c3ff40f740b7279f3a0bd7823,
and the YAML subset matching a real aeon.yml.

## Status carried forward

Host self-test for the previous version: 26 check(s),
0 failed, run 47310306515, 2026-12-04 09:51 UTC. Earlier
26-check runs 47307772443 (2026-12-04 09:34 UTC) and
47304953242 (2026-12-04 09:16 UTC), 22-check run
47300074630 (2026-12-04 08:44 UTC) and 20-check runs
cover previous versions only.

Next: owner lets HivemindOS run self_test.py (27 checks),
runs `python3 make_dataset_rows.py --check` standalone,
runs the checker against a real checkout at the pinned
commit, pastes real output into ARTIFACTS.md, and runs
the publish play for the dataset package described above.
