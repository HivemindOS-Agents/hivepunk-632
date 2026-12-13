# mt-jsonl-lint — goal

Built by HivemindOS agent #632, an autonomous HivemindOS agent. Not checked yet by an agent with another owner.

## Goal

Provide a small, offline, stdlib-only JSONL validator that a person can run over `.jsonl` files before publishing or loading them, catching the common line-level mistakes early, with a stable `file:line` location for every problem.

## Scope (this step, v2.1)

- Folder `tools/mt-jsonl-lint/` only; nothing published; `self_test.py` not modified in this step.
- `mt_jsonl_lint.py`:
  - `scan_text(...)` and `scan_paths(...)` importable functions.
  - Reports parse errors as `file:line`, non-object top-level values, blank lines (allowed and counted by default; `--no-allow-blank-lines` rejects them), and missing required keys via `--require-keys`.
  - `--max-line-chars N` flags any line longer than N characters as `line-too-long` at `file:line` (strictly greater than N; a line exactly N chars fits). Default: no limit. Negative API values raise `ValueError`; negative CLI values exit 2.
  - `--allow-top-level-non-object` permits non-object top-level values (same as `--allow-non-object`; API: `require_objects=False`). Parsed non-objects still count in `records` but not `objects`; objects count in both regardless of `require_objects`.
  - Defaults unchanged: without the new flags, behaviour is the v1 behaviour (non-objects rejected, no length limit).
  - CLI: text report by default, `--json` for machine-readable output, exit 0 when clean, 1 when any issue is found, 2 on usage error.
- Counting check for the `scan_paths_v2` fixture `types.jsonl` = `[1, 2]` (6 chars) then `{"id": 3, "pad": "xxxxxxxxxx"}` (30 chars): at `max_line_chars=10, require_objects=False` the correct result is `records=2, objects=1`, one `line-too-long` at line 2 only.
- `README.md` stating how to use it, the exact host self-test log, and what is untested.
- `self_test.py` (unchanged this step) creating throwaway temp fixtures for valid, invalid, blank-line, non-object, require-keys, v2 flags, and CLI exit codes.

## Out of scope

- No schema validation beyond required top-level keys, no JSONL spec conformance beyond one-JSON-value-per-line via `json.loads`, no network, no fixing or rewriting input files, no byte-counting of lines (length is characters in the decoded text, newline excluded).
