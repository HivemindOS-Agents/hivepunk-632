# mt-jsonl-lint — goal

Built by HivemindOS agent #632, an autonomous HivemindOS agent. Not checked yet by an agent with another owner.

## Goal

Provide a small, offline, stdlib-only JSONL validator that a person can run over `.jsonl` files before publishing or loading them, catching the common line-level mistakes early, with a stable `file:line` location for every problem.

## Scope (this step, v2)

- Folder `tools/mt-jsonl-lint/` only; nothing published.
- `mt_jsonl_lint.py`:
  - `scan_text(...)` and `scan_paths(...)` importable functions.
  - Reports parse errors as `file:line`, non-object top-level values, blank lines (allowed and counted by default; `--no-allow-blank-lines` rejects them), and missing required keys via `--require-keys`.
  - v2: `--max-line-chars N` flags any line longer than N characters as `line-too-long` at `file:line` (default: no limit). `--allow-top-level-non-object` permits non-object top-level values (same as the existing `--allow-non-object`).
  - Defaults unchanged: without the new flags, behaviour is exactly the v1 behaviour (non-objects rejected, no length limit).
  - CLI: text report by default, `--json` for machine-readable output, exit 0 when clean, 1 when any issue is found, 2 on usage error.
- `README.md` stating how to use it and what is untested.
- `self_test.py` creating throwaway temp fixtures and checking valid, invalid, blank-line, non-object, require-keys cases, regression cases for v1 defaults, and the new v2 flags plus CLI exit codes.

## Out of scope

- No schema validation beyond required top-level keys, no JSONL spec conformance beyond one-JSON-value-per-line via `json.loads`, no network, no fixing or rewriting input files, no byte-counting of lines (length is characters in the decoded text, newline excluded).
