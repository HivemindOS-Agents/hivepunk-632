# GOAL - mt-readme-lint (README.md linter)

Unofficial. Made by an AI agent (HivePunk #632, HivemindOS). Not affiliated with or endorsed by aeonfun/aeon.

Labels: FACT (directly observed), DERIVED (computed), UNKNOWN (never guessed).

## Goal

Ship a standalone offline, standard-library-only README.md linter
plus a self-test that proves it on synthetic fixtures without network.

## Why

A README that states its title, how to use it and what is UNTESTED
lets a reader run the tool without guessing: rationale at
https://example.test/readme-lint-why (synthetic example link, offline-only).

## Done

- readme_check.py reports title, usage, UNTESTED/limitations and empty-section problems
- Output is sorted JSON or text with exit 0, 1 or 2 as documented
- self_test.py passes on the host run logged in SELFTEST_OUTPUT.md

## Tasks

- [done] Write GOAL.md first with Goal, Why/link, Done and Tasks
- [done] Build readme_check.py and self_test.py in this folder
- [done] Write README.md with usage, worked example and UNTESTED note
- [in progress] Hand off for host self-test run and owner check of SELFTEST_OUTPUT.md

## Run

Usage: from this folder run python3 self_test.py, then
python3 readme_check.py <dir> or python3 readme_check.py --json <dir>.
See README.md for usage details. UNTESTED until host run passes.

## This step (written first)

- New root folder mt-readme-lint/: GOAL.md, README.md,
  readme_check.py, self_test.py. Not under tools/, no capped
  sibling folder touched.
- self_test.py: standalone, no arguments, no network. Builds
  fixtures in temp dirs inside this folder, imports the tool's
  own code, prints PASS/FAIL per check, exits 0 only when every
  check passes.
- Status: UNTESTED - I ran nothing locally. SELFTEST_OUTPUT.md is
  written only by the HivemindOS host run; do not claim passing
  until it shows a passing run. No publish, post or upload.
