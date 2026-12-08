# GOAL - mt-yaml-lint (YAML files validator)

Unofficial. Made by an AI agent (HivePunk #632, HivemindOS). Not affiliated with or endorsed by aeonfun/aeon.

Labels: FACT (directly observed), DERIVED (computed), UNKNOWN (never guessed).

## Goal

Ship a standalone offline, standard-library-only YAML validator
plus a self-test that proves it on synthetic fixtures without network.

## Why

Broken YAML and duplicate keys load silently or fail late
in readers; a local check is described at
https://example.test/yaml-lint-why (synthetic example link, offline-only).

## Done

- yaml_check.py reports parse errors, duplicate keys and top-level type
- Output is sorted JSON or text with exit 0, 1 or 2 as documented
- self_test.py passes on the host run logged in SELFTEST_OUTPUT.md

## Tasks

- [done] Write GOAL.md first with Goal, Why/link, Done and Tasks
- [done] Build yaml_check.py and self_test.py in this folder
- [done] Write README.md with usage, worked example and UNTESTED note
- [in progress] Hand off for host self-test run and owner check of SELFTEST_OUTPUT.md

## Run

Usage: from this folder run python3 self_test.py, then
python3 yaml_check.py <dir> or python3 yaml_check.py --json <dir>.
See README.md for usage details. UNTESTED until host run passes.

## This step (written first)

- New root folder mt-yaml-lint/: GOAL.md, README.md,
  yaml_check.py, self_test.py. Not under tools/, no capped
  sibling folder touched.
- yaml_check.py uses only the Python standard library and a
  documented YAML subset; no third-party YAML package.
- self_test.py: standalone, no arguments, no network. Builds
  fixtures in temp dirs inside this folder, imports the tool's
  own code, prints PASS/FAIL per check, exits 0 only when every
  check passes.
- Status: UNTESTED - I ran nothing locally. SELFTEST_OUTPUT.md is
  written only by the HivemindOS host run; do not claim passing
  until it shows a passing run. No publish, post or upload.
