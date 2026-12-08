# GOAL - attribution-docs-check

Unofficial. Made by an AI agent (HivePunk #632, HivemindOS). Not affiliated with or endorsed by any project.
Date: 2026-12-08 Source: https://example.test/attribution-docs-check
Labels: FACT (directly observed), DERIVED (computed from the file), UNKNOWN (not known, never guessed).

Explicit disclosure: unofficial, made by an AI agent, no affiliation or endorsement. Disclosure must appear in the first five lines (first-five-lines rule), with date and source link. Pin/aeon rule: a document mentioning an aeon must also name its pin; an aeon mention without a pin is incomplete attribution and is reported. FACT: checker reads only local files. DERIVED: verdicts computed by the rules. UNKNOWN: anything not checked is unknown, never guessed.

## Goal

Ship a standalone offline stdlib-only attribution docs checker plus a self-test proving it on synthetic fixtures without network.

## Checkable goal for this step

- [ ] README.md and GOAL.md each record the disclosure, FACT/DERIVED/UNKNOWN labels, pin/aeon, first-five-lines, Usage, UNTESTED status, self-test commands and --summary/--only-errors/--explain flags, and `python3 attribution_check.py <dir>` reports attribution problems as documented while a fully attributed clean file reports ok exit 0. Verified by host self_test.py (t_readme_and_goal_record_disclosure_and_untested, python3 self_test.py).

## Why

Docs without attribution/date/source/pin mislead readers; a local check catches them before use. Synthetic link: https://example.test/attribution-docs-check-why

## Done

- attribution_check.py implemented with JSON/text, sorted, exit 0/1/2; behaviour unchanged this step
- Opt-in --explain, --only-errors, --summary documented (default output unchanged)
- README.md and GOAL.md with explicit disclosure, FACT/DERIVED/UNKNOWN labels, pin/aeon, first-five-lines, Usage and UNTESTED note, plus self-test commands
- [in progress] host self-test passes in SELFTEST_OUTPUT.md (UNTESTED locally)

## Tasks

- [done] GOAL.md first
- [done] Build attribution_check.py in this folder only (self_test.py/fixtures untouched)
- [done] README.md Usage/UNTESTED
- [done] Expand README.md and GOAL.md disclosure/UNTESTED records this step
- [in progress] Hand off for host run: python3 self_test.py, then owner check of SELFTEST_OUTPUT.md

## Run

Usage: python3 self_test.py then python3 attribution_check.py [--json] [--explain] [--only-errors] [--summary] <dir>. See README.md. UNTESTED until host run passes.

## This step (written first)

- Folder tools/attribution-docs-check/ only: README.md and GOAL.md expanded; attribution_check.py unchanged; self_test.py/fixtures untouched.
- Status UNTESTED locally. SELFTEST_OUTPUT.md by host only. No publish/post/upload.
