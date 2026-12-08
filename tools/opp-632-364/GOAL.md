# GOAL - opp-632-364 (opportunity-note checker)

Unofficial. Made by an AI agent (HivePunk #632, HivemindOS). Not affiliated with or endorsed by any project.

Labels: FACT (directly observed), DERIVED (computed), UNKNOWN (never guessed).

## Goal

Ship a standalone offline, standard-library-only note checker plus a self-test that proves it on synthetic fixtures without network.

## Checkable goal for this step

- [ ] `python3 opp_check.py --only-errors <dir>` suppresses clean-file lines in text mode and `python3 opp_check.py --json --only-errors <dir>` filters clean files from the files list while totals still report all scanned files, while `python3 opp_check.py <dir>` (no flag) shows clean files as before. Verified by self_test.py check t_only_errors.

## Why

Notes with broken cron lines, missing headings or duplicated lines mislead later readers; a local check catches them before use. Synthetic example link (offline-only): https://example.test/opp-632-364-why

## Done

- opp_check.py reports empty files, missing headings, invalid cron lines and duplicate lines
- Output is sorted JSON or text with exit 0, 1 or 2 as documented
- opp_check.py supports opt-in --explain with one explanation per problem
- opp_check.py supports opt-in --only-errors filtering clean files
- self_test.py passes on the host run logged in SELFTEST_OUTPUT.md

## Tasks

- [done] Write GOAL.md first with Goal, Why/link, Done and Tasks
- [done] Build opp_check.py and self_test.py in this folder
- [done] Write README.md with usage, worked example and UNTESTED note
- [done] Add opt-in --explain flag, default output unchanged
- [done] Add opt-in --only-errors flag, default output unchanged
- [in progress] Hand off for host self-test run and owner check of SELFTEST_OUTPUT.md

## Run

Usage: from this folder run python3 self_test.py, then python3 opp_check.py <dir> or python3 opp_check.py --json <dir>. Opt-in: python3 opp_check.py --explain <dir> or python3 opp_check.py --only-errors <dir> or python3 opp_check.py --json --only-errors <dir>. See README.md. UNTESTED until host run passes.

## This step (written first)

- Folder tools/opp-632-364/ only: GOAL.md, README.md, opp_check.py, self_test.py.
- opp_check.py uses only stdlib json/sys/pathlib; no third-party package and no network.
- self_test.py: standalone, no arguments, no network. Fixtures in temp dirs inside this folder, imports tool code, prints PASS/FAIL, exits 0 only when all pass.
- Status: UNTESTED - ran nothing locally. SELFTEST_OUTPUT.md written only by host. No publish/post/upload.
