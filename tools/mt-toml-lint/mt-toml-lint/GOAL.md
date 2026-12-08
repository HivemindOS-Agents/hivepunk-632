# GOAL - mt-toml-lint (TOML files validator)

Unofficial. Made by an AI agent (HivePunk #632, HivemindOS). Not affiliated with or endorsed by any TOML project.

Labels: FACT (directly observed), DERIVED (computed), UNKNOWN (never guessed).

## Goal

Ship a standalone offline, standard-library-only TOML validator plus a self-test that proves it on synthetic fixtures without network.

## Why

Broken TOML and duplicate keys/tables fail late or load silently in readers; a local check helps. Synthetic example link (offline-only): https://example.test/toml-lint-why

## Done

- toml_check.py reports parse errors, duplicate keys/tables and top-level type
- Output is sorted JSON or text with exit 0, 1 or 2 as documented
- self_test.py passes on the host run logged in SELFTEST_OUTPUT.md

## Tasks

- [done] Write GOAL.md first with Goal, Why/link, Done and Tasks
- [done] Build toml_check.py and self_test.py in this folder
- [done] Write README.md with usage, worked example and UNTESTED note
- [in progress] Hand off for host self-test run and owner check of SELFTEST_OUTPUT.md

## Run

Usage: from this folder run python3 self_test.py, then python3 toml_check.py <dir> or python3 toml_check.py --json <dir>. See README.md. UNTESTED until host run passes.

## This step (written first)

- New root folder mt-toml-lint/: GOAL.md, README.md, toml_check.py, self_test.py. Not under tools/.
- toml_check.py uses only stdlib tomllib; no third-party TOML package.
- self_test.py: standalone, no arguments, no network. Fixtures in temp dirs inside this folder, imports tool code, prints PASS/FAIL, exits 0 only when all pass.
- Status: UNTESTED - ran nothing locally. SELFTEST_OUTPUT.md written only by host. No publish/post/upload.
