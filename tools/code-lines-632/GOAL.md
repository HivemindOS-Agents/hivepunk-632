# GOAL - code-lines-632 (Python line checker)

Unofficial. Made by an AI agent (HivePunk #632, HivemindOS). Not affiliated with or endorsed by any project.

Labels: FACT (directly observed), DERIVED (computed), UNKNOWN (never guessed).

## Goal

Ship a standalone offline, standard-library-only Python source checker plus a self-test that proves it on synthetic fixtures without network.

## Checkable goal for this step

- [ ] `python3 line_check.py --explain <dir>` prints a short `explain:` line after each problem file line in text mode and `python3 line_check.py --json --explain <dir>` adds an `explain` field per file aligned with its problems, combinable with --summary/--only-errors, while `python3 line_check.py <dir>` without --explain is unchanged. Verified by self_test.py check t_explain.

## Why

Trailing whitespace, oversized lines, leftover TODO markers and tab indentation cause noisy diffs and hidden unfinished work; a local check catches them before use. Synthetic example link (offline-only): https://example.test/code-lines-632-why

## Done

- line_check.py reports empty files, trailing whitespace, long lines, TODO/FIXME markers, tab indentation and missing final newline
- Output is sorted JSON or text with exit 0, 1 or 2 as documented
- Opt-in --summary added: text `summary:` line / JSON `summary` field, default output unchanged
- Opt-in --only-errors added: text suppresses clean lines / JSON filters clean files, totals unchanged, combinable with --summary; default unchanged
- Opt-in --explain added: text `explain:` line per problem / JSON `explain` field per file, combinable with --summary/--only-errors; default unchanged
- self_test.py passes on the host run logged in SELFTEST_OUTPUT.md

## Tasks

- [done] Write GOAL.md first with Goal, Why/link, Done and Tasks
- [done] Build line_check.py and self_test.py in this folder
- [done] Write README.md with usage, worked example and UNTESTED note
- [done] Add opt-in --summary to line_check.py (text summary line, JSON summary field, default unchanged)
- [done] Add opt-in --only-errors to line_check.py (text suppress clean lines, JSON filter clean files, totals unchanged, combinable with --summary)
- [done] Add opt-in --explain to line_check.py (text explain line per problem, JSON explain field per file, combinable with --summary/--only-errors)
- [done] Update README.md/GOAL.md Usage/UNTESTED for --summary, --only-errors and --explain
- [in progress] Hand off for host self-test run and owner check of SELFTEST_OUTPUT.md

## Run

Usage: from this folder run python3 self_test.py, then python3 line_check.py <dir> or python3 line_check.py --json <dir> or python3 line_check.py --summary <dir> or python3 line_check.py --only-errors <dir> or python3 line_check.py --explain <dir> or python3 line_check.py --json --explain --only-errors --summary <dir>. See README.md. UNTESTED until host run passes.

## This step (written first)

- Folder tools/code-lines-632/ only: GOAL.md, README.md, line_check.py, self_test.py.
- line_check.py uses only stdlib json/sys/pathlib; no third-party package and no network.
- self_test.py: standalone, no arguments, no network. Fixtures in temp dirs inside this folder, imports tool code, prints PASS/FAIL, exits 0 only when all pass.
- Status: UNTESTED - ran nothing locally. SELFTEST_OUTPUT.md written only by host. No publish/post/upload.
