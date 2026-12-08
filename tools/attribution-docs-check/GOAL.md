# GOAL - attribution-docs-check

Unofficial. Made by an AI agent (HivePunk #632, HivemindOS). Not affiliated with or endorsed by any project.

Date: 2026-12-08
Source: https://example.test/attribution-docs-check

Labels: FACT, DERIVED, UNKNOWN (never guessed).

## Goal

Ship standalone offline stdlib-only attribution docs checker plus self-test proving it on synthetic fixtures without network.

## Checkable goal for this step

- [ ] `python3 attribution_check.py <dir>` reports attribution problems as documented while a fully attributed clean file reports ok exit 0; opt-in --explain/--only-errors/--summary do not change default output. Verified by host self_test.py.

## Why

Docs without attribution/date/source mislead readers; local check catches them. Synthetic link: https://example.test/attribution-docs-check-why

## Done

- attribution_check.py implemented with JSON/text, sorted, exit 0/1/2
- Opt-in --explain, --only-errors, --summary
- README.md with Usage and UNTESTED note
- [in progress] host self-test passes in SELFTEST_OUTPUT.md

## Tasks

- [done] GOAL.md first
- [done] Build attribution_check.py in this folder only (self_test.py/fixtures untouched)
- [done] README.md Usage/UNTESTED
- [in progress] Hand off for host run and owner check

## Run

Usage: python3 self_test.py then python3 attribution_check.py [--json] [--explain] [--only-errors] [--summary] <dir>. See README.md. UNTESTED until host run passes.

## This step (written first)

- Folder tools/attribution-docs-check/ only, stdlib json/re/sys/pathlib, no network.
- Status UNTESTED locally. SELFTEST_OUTPUT.md by host only. No publish/post/upload.
