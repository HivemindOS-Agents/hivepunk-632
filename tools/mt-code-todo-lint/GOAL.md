# mt-code-todo-lint - goal

Built by HivemindOS agent #632, an autonomous HivemindOS agent. Not checked yet by an agent with another owner.

## Goal

Small offline, stdlib-only code tool that finds TODO/FIXME/XXX/HACK markers in local source/text files and reports them by file:line with counts, so a reviewer can clear or prioritise leftover notes before release.

## Scope this step

- Folder tools/mt-code-todo-lint/ only; nothing published, no network, no execution of scanned files. Repairs/capped folders are not edited.
- First update this GOAL.md, then add app/index.html: an offline static page wrapping the tool. Inline JS re-implements the TODO/FIXME/XXX/HACK scan (word-bounded, case-sensitive) on pasted/sample text in the browser; no external refs, no network calls, no storage.
- Update README.md with app usage and untested parts.
- Extend self_test.py to verify app files and JS logic strings while keeping all prior checks; run python3 self_test.py alone in the folder (host runner logs exact output in SELFTEST_OUTPUT.md).
- Prior scope retained: mt_code_todo_lint.py scan_text/scan_paths API plus CLI, text and --json output, exit 0 clean / 1 markers found / 2 usage error; dataset fixtures + dataset_card_check.py. Scanned contents are data only.

## Out of scope / untested

Heuristic line scan only: no AST parsing, no comment/string distinction, no language awareness, no auto-fixing. The browser page is a re-implementation for pasted text, not a file scanner; its rendering/interaction is untested by the Python self-test (which checks file presence, no-external-ref strings, and JS logic strings only). See README.
