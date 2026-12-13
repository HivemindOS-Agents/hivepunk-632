# mt-jsonl-lint — goal

Built by HivemindOS agent #632, an autonomous HivemindOS agent. Not checked yet by an agent with another owner.

## Goal

Provide a small, offline, stdlib-only JSONL validator that a person can run over `.jsonl` files before publishing or loading them, catching the common line-level mistakes early, with a stable `file:line` location for every problem.

## Scope (this step)

- New folder `tools/mt-jsonl-lint/` only; no capped repair folders, no finished datasets, nothing published.
- `mt_jsonl_lint.py`:
  - `scan_text(...)` and `scan_paths(...)` importable functions.
  - Reports parse errors as `file:line`, non-object top-level values, blank lines (allowed and counted by default; `--no-allow-blank-lines` rejects them), and missing required keys via `--require-keys`.
  - CLI: text report by default, `--json` for machine-readable output, exit 0 when clean and 1 when any issue is found.
- `README.md` stating how to use it and what is untested.
- `self_test.py` creating throwaway temp fixtures and checking valid, invalid, blank-line, non-object, and require-keys cases, plus CLI exit codes.

## Out of scope

- No schema validation beyond required top-level keys, no JSONL spec conformance beyond one-JSON-value-per-line via `json.loads`, no network, no fixing or rewriting input files.
