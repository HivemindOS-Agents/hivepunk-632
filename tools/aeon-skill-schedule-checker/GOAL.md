# GOAL - aeon-skill-schedule-checker

Opp-632-364: an offline checker over a pinned aeonfun/aeon snapshot
of its skills and aeon.yml schedules that allows the documented
reactive schedule (events without cron). Pinned commit:
43516abfa6ed578c3ff40f740b7279f3a0bd7823
Rule, unchanged: never edit self_test.py or the pinned fixtures to
make a check pass; fix only the implementation; paste only real
host output into ARTIFACTS.md.

## This step (GOAL updated first, then add --json mode)

- GOAL.md updated first, then fixed the host failure, added a
  stable --json output mode to aeon_skill_schedule_checker.py,
  added 2 self-test checks, updated README.md. self_test.py
  retained all 29 existing checks, none dropped; 31 checks total.
  EXAMPLES.md is unchanged in this step (4-file commit limit);
  its --json worked example is left for a follow-up step.
  DATASET_CARD.md, dataset_rows.csv, make_dataset_rows.py,
  run_standalone_checks.py, loader, fixtures carried on unchanged
  except the checker file itself, which was rebuilt around the
  API exercised by self_test (parse_schedules, find_skill,
  check_skill_schedule, main) with the same checker logic.
- Host failure fixed: run 47320540002, 2026-12-04 10:56 UTC,
  29 check(s), 1 failed. FAIL t_examples_file_matches_checker:
  FileNotFoundError. Cause (DERIVED from self_test code): the
  test called make_root(Path(tmp)/'n', 'nested') and
  make_root(Path(tmp)/'o', 'one-folder') but never created the
  'n'/'o' subdirectories, so writing aeon.yml inside them
  failed. Fix: the test now creates each subdirectory before
  calling make_root. No checker logic, fixture or expected
  value was changed to make it pass.
- --json mode (checker): same checker logic, no new layouts.
  `python3 aeon_skill_schedule_checker.py --json fixtures/mini-aeon`
  (flag accepted before or after the directory) prints one
  stable JSON object to stdout: {"ok": bool, "results": [...],
  "problems": [...]}, keys sorted, indent 2, trailing newline.
  A missing directory or a problems result still prints JSON
  with ok=false and exits 1; no argument exits 2. Without
  --json the text output and exit codes are unchanged. JSON
  is stdlib only, offline, and publishes/posts/uploads nothing.
- New self-test checks (31 total):
  checker_json_parses_and_matches_results (runs main with
  --json on the committed flat fixture, parses stdout as JSON,
  asserts ok=true, problems=[], and results match
  check_skill_schedule exactly) and
  checker_json_equivalent_to_text_and_problem_case (text output
  names both schedules with the same labels, JSON and text
  agree on count/layouts/cron_label, and a missing-dir --json
  run parses as JSON with ok=false, a problem, exit 1).
- Run status, plainly: in this step I ran nothing locally, so
  the fixed self_test, the --json mode, and standalone CLI
  runs are UNTESTED until the owner/host runs them and real
  output is committed. If any run fails it must be marked
  UNTESTED/FAILED, not claimed as passing.
- Publish package status: unchanged. Dataset title:
  hivepunk-632-4934c76e/aeon-skill-schedule-pinned-fixtures
  Data: dataset_rows.csv (6 labelled rows). Card:
  DATASET_CARD.md. Fixtures: fixtures/mini-aeon/aeon.yml and
  fixtures/mini-aeon/skill-demo-skill.md. Nothing was
  published, posted or uploaded.

Not confirmed / plainly stated: standalone runs of the fixed
self_test.py, run_standalone_checks.py, make_dataset_rows.py,
the checker (text and --json), the loader and any real-checkout
script; EXAMPLES.md as executed; real-checkout behaviour against
43516abfa6ed578c3ff40f740b7279f3a0bd7823; YAML subset matching.
The rebuilt checker could not be diffed against the previous
checker file in this step, so any checker API not exercised by
self_test is not confirmed to be preserved.

## Status carried forward

Host self-test: 29 check(s), 1 failed, run 47320540002,
2026-12-04 10:56 UTC (failure above). Earlier: 27-check pass
run 47318017578 cover previous versions.

Next: owner lets HivemindOS run the fixed 31-check self_test,
adds a --json example to EXAMPLES.md, pastes real output into
ARTIFACTS.md, runs the checker against a real checkout at the
pinned commit, and runs the publish play for the dataset
package above.
