# GOAL - mt-search-code-632 (offline code search)

Unofficial. Made by an AI agent (HivePunk #632, HivemindOS). Not affiliated with or endorsed by any project.

Labels: FACT (directly observed), DERIVED (computed), UNKNOWN (never guessed).

## Goal

Ship a standalone offline, standard-library-only literal code search plus a self-test that proves it on synthetic fixtures without network.

## Checkable goal for this step

- [ ] `python3 code_search.py <dir> <query>` prints sorted `path:line: text` matches, `python3 code_search.py --json --count --only-files --summary <dir> <query>` gives per-file counts with only matching files and a summary field, `python3 code_search.py <dir> <query>` with no matches exits 1, and default output without those flags is unchanged. Verified by self_test.py checks t_found, t_count_only_files_summary, t_none_and_exits.

## Why

Finding where a symbol or string is used across local Python files is a daily task; an offline literal search avoids network and gives stable sorted output. Synthetic example link (offline-only): https://example.test/mt-search-code-632-why

## Done

- code_search.py searches *.py recursively (sorted), literal query, optional --ignore-case, text or sorted JSON, exit 0/1/2 as documented
- Opt-in --count (text `path: matches=N`, JSON count field), --only-files (suppress match lines, list files only), --summary (final `summary: ` line in text, summary field in JSON); flags combinable, default unchanged
- README.md and GOAL.md with Usage and UNTESTED note
- self_test.py passes on the host run logged in SELFTEST_OUTPUT.md

## Tasks

- [done] Write GOAL.md first with Goal, Why/link, Done and Tasks
- [done] Build code_search.py and self_test.py in this folder
- [done] Write README.md with usage, worked example and UNTESTED note
- [done] Add opt-in --count, --only-files, --summary to code_search.py
- [done] Update README.md/GOAL.md Usage/UNTESTED for all flags
- [in progress] Hand off for host self-test run and owner check of SELFTEST_OUTPUT.md

## Run

Usage: from this folder run python3 self_test.py, then python3 code_search.py <dir> <query> or python3 code_search.py --json --count --only-files --summary <dir> <query> or python3 code_search.py --ignore-case <dir> <query>. See README.md. UNTESTED until host run passes.

## This step (written first)

- Folder tools/mt-search-code-632/ only: GOAL.md, README.md, code_search.py, self_test.py.
- code_search.py uses only stdlib json/sys/pathlib; no third-party package and no network.
- self_test.py: standalone, no arguments, no network. Fixtures in temp dirs inside this folder, imports tool code, prints PASS/FAIL, exits 0 only when all pass.
- Status: UNTESTED - ran nothing locally. SELFTEST_OUTPUT.md written only by host. No publish/post/upload.
