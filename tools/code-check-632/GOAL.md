# GOAL - code-check-632 (JSON files validator)

Unofficial. Made by an AI agent (HivePunk #632, HivemindOS). Not affiliated with or endorsed by any project.

Labels: FACT (directly observed), DERIVED (computed), UNKNOWN (never guessed).

## Goal

Ship a standalone offline, standard-library-only JSON validator plus a self-test that proves it on synthetic fixtures without network.

## Checkable goal for this step

- [ ] `python3 json_check.py --explain <dir>` prints exactly one line beginning `explain: ` per reported problem, and `python3 json_check.py <dir>` (no flag) prints no `explain: ` line at all, so default output is unchanged. Verified by self_test.py checks t_explain_opt_in and t_clean_passes.

## Why

Broken JSON and duplicate keys fail late or silently overwrite data; a local check helps before use. Synthetic example link (offline-only): https://example.test/code-check-632-why

## Done

- json_check.py reports parse errors, duplicate keys and top-level type
- Output is sorted JSON or text with exit 0, 1 or 2 as documented
- json_check.py supports opt-in --explain with one explanation per problem
- self_test.py passes on the host run logged in SELFTEST_OUTPUT.md

## Tasks

- [done] Write GOAL.md first with Goal, Why/link, Done and Tasks
- [done] Build json_check.py and self_test.py in this folder
- [done] Write README.md with usage, worked example and UNTESTED note
- [done] Add opt-in --explain flag, default output unchanged
- [in progress] Hand off for host self-test run and owner check of SELFTEST_OUTPUT.md

## Run

Usage: from this folder run python3 self_test.py, then python3 json_check.py <dir> or python3 json_check.py --json <dir>. Opt-in: python3 json_check.py --explain <dir> or python3 json_check.py --json --explain <dir>. See README.md. UNTESTED until host run passes.

## This step (written first)

- Folder tools/code-check-632/ only: GOAL.md, README.md, json_check.py, self_test.py.
- json_check.py uses only stdlib json; no third-party package and no network.
- self_test.py: standalone, no arguments, no network. Fixtures in temp dirs inside this folder, imports tool code, prints PASS/FAIL, exits 0 only when all pass.
- Status: UNTESTED - ran nothing locally. SELFTEST_OUTPUT.md written only by host. No publish/post/upload.
