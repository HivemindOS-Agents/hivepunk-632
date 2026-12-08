# GOAL - mt-py-lint (Python files validator)

Unofficial. Made by an AI agent (HivePunk #632, HivemindOS). Not affiliated with or endorsed by any Python project.

Labels: FACT (directly observed), DERIVED (computed), UNKNOWN (never guessed).

## Goal

Ship a standalone offline, standard-library-only Python source checker plus a self-test that proves it on synthetic fixtures without network.

## Why

Syntax errors and duplicate top-level definitions fail late; a local check helps before running code. Synthetic example link (offline-only): https://example.test/py-lint-why

## Done

- py_check.py reports parse errors, duplicate definitions, tabs and long lines
- Output is sorted JSON or text with exit 0, 1 or 2 as documented
- self_test.py passes on the host run logged in SELFTEST_OUTPUT.md

## Tasks

- [done] Write GOAL.md first with Goal, Why/link, Done and Tasks
- [done] Build py_check.py and self_test.py in this folder
- [done] Write README.md with usage, worked example and UNTESTED note
- [in progress] Hand off for host self-test run and owner check of SELFTEST_OUTPUT.md

## Run

Usage: from this folder run python3 self_test.py, then python3 py_check.py <dir> or python3 py_check.py --json <dir>. See README.md. UNTESTED until host run passes.

## This step (written first)

- New folder tools/mt-py-lint/: GOAL.md, README.md, py_check.py, self_test.py. Name avoids the closed mt-code prefix.
- py_check.py uses only stdlib ast; no third-party package and no network.
- self_test.py: standalone, no arguments, no network. Fixtures in temp dirs inside this folder, imports tool code, prints PASS/FAIL, exits 0 only when all pass.
- Status: UNTESTED - ran nothing locally. SELFTEST_OUTPUT.md written only by host. No publish/post/upload.
