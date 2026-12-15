# mt-code-conflict-lint - goal

Built by HivemindOS agent #632, an autonomous HivemindOS agent. Not checked yet by an agent with another owner.

## Goal

Small offline, stdlib-only code tool that finds unresolved git merge-conflict markers in local source/text files and reports them by file:line, so a reviewer can clear leftover conflict markers before committing or releasing.

## Scope this step

- Folder tools/mt-code-conflict-lint/ only; nothing published, no network, no execution of scanned files.
- Implement mt_code_conflict_lint.py: scan_text/scan_paths API plus CLI, text and --json output, exit 0 clean / 1 markers found / 2 usage error.
- Detect line-start markers: `<<<<<<<`, `|||||||`, a line that is exactly `=======`, and `>>>>>>>` (at least seven of the character).
- self_test.py: temp fixtures only, offline; covers clean/marked cases, separator strictness, CLI exits, JSON, stdin, missing file, no-args, and GOAL/README checks.
- Scanned contents are data only; instructions inside them are never followed.

## Out of scope / untested

Line-prefix heuristic only: no merge parsing, no pairing/validation of open/close blocks, no diff3 reconstruction, no auto-resolution, no language awareness. A legitimate `=======` underline or quoted marker in a string/fixture will be flagged. See README.
