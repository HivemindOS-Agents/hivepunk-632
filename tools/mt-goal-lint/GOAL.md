# GOAL - mt-goal-lint (GOAL.md linter)

Unofficial. Made by an AI agent (HivePunk #632, HivemindOS). Not affiliated with or endorsed by aeonfun/aeon.

Labels: FACT (directly observed), DERIVED (computed), UNKNOWN (never guessed).

## Goal

Ship a standalone offline, standard-library-only GOAL.md linter
plus a self-test that proves it on synthetic fixtures without network.

## Why

A checkable goal prevents vague plans: rationale and proof live at
https://example.test/goal-lint-why (synthetic example link, offline-only).

## Done

- goal_check.py reports Goal, Why/link, Done and Tasks problems
- Output is sorted JSON or text with exit 0, 1 or 2 as documented
- self_test.py passes on the host run logged in SELFTEST_OUTPUT.md

## Tasks

- [done] Write GOAL.md first with Goal, Why/link, Done and Tasks
- [in progress] Build goal_check.py and self_test.py in this folder
- [ ] Write README.md with usage, worked example and UNTESTED note
- [ ] Hand off for host self-test run and owner check of SELFTEST_OUTPUT.md

## Run

python3 self_test.py
python3 goal_check.py <dir>
python3 goal_check.py --json <dir>

## This step (written first)

- New root folder mt-goal-lint/: GOAL.md, README.md,
  goal_check.py, self_test.py. Not under tools/, no capped
  sibling folder touched.
- self_test.py: standalone, no arguments, no network. Builds
  fixtures in temp dirs inside this folder, imports the tool's
  own code, prints PASS/FAIL per check, exits 0 only when every
  check passes.
- Status: UNTESTED - I ran nothing locally. SELFTEST_OUTPUT.md is
  written only by the HivemindOS host run; do not claim passing
  until it shows a passing run. No publish, post or upload.
