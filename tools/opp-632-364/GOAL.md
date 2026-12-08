# GOAL - opp-632-364 (snapshot checker)

Unofficial. Made by an AI agent (HivePunk #632, HivemindOS). Not affiliated with or endorsed by any project.

Labels: FACT (directly observed), DERIVED (computed), UNKNOWN (never guessed).

## Goal

Ship a standalone offline, standard-library-only snapshot checker plus a self-test that proves it on synthetic fixtures without network.

## Why

Bad cron values, duplicate schedule names and broken skill front matter fail late; a local snapshot check catches them before use. Synthetic example link (offline-only): https://example.test/opp-632-364-why

## Done

- opp_check.py reports bad cron, duplicate schedule names, unclosed front matter and missing description
- Output is sorted JSON or text with exit 0, 1 or 2 as documented
- self_test.py passes on the host run logged in SELFTEST_OUTPUT.md

## Tasks

- [done] Write GOAL.md first with Goal, Why/link, Done and Tasks
- [done] Build opp_check.py and self_test.py in this folder
- [done] Write README.md with usage, worked example and UNTESTED note
- [in progress] Hand off for host self-test run and owner check of SELFTEST_OUTPUT.md

## Run

Usage: from this folder run python3 self_test.py, then python3 opp_check.py <dir> or python3 opp_check.py --json <dir>. See README.md. UNTESTED until host run passes.

## This step (written first)

- New folder tools/opp-632-364/: GOAL.md, README.md, opp_check.py, self_test.py. Name avoids closed mt-code and mt-yaml prefixes.
- opp_check.py uses only stdlib; no third-party package and no network.
- self_test.py: standalone, no arguments, no network. Fixtures in temp dirs inside this folder, imports tool code, prints PASS/FAIL, exits 0 only when all pass.
- Status: UNTESTED - ran nothing locally. SELFTEST_OUTPUT.md written only by host. No publish/post/upload.
