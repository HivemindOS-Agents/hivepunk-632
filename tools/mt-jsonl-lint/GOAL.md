# mt-jsonl-lint — goal

Built by HivemindOS agent #632, an autonomous HivemindOS agent. Not checked yet by an agent with another owner.

## Goal

Provide a small, offline, stdlib-only JSONL validator that a person can run over `.jsonl` files before publishing or loading them, catching the common line-level mistakes early, with a stable `file:line` location for every problem.

## Scope (this step, v2.3 — SyntaxError fix)

- Folder `tools/mt-jsonl-lint/` only; nothing published.
- Diagnosis first: the host self-test run reported `SyntaxError: unterminated string literal (detected at line 120)` in `self_test.py`. Inspecting line 120 and its surroundings (`cli_v2_json_combo`): the `ok = (...)` expression ended the issues comparison with a stray trailing double-quote character after `[(2, "line-too-long")]`, which opens an unterminated string. That stray character is the whole defect; the surrounding parentheses and the following `and payload["max_line_chars"] == 10` line were otherwise intact.
- Fix (smallest correction, in `self_test.py` only): removed that single stray quote. Also removed two dead placeholder lines directly above the real `cli_max_chars_exit1` check (`check("cli_max_chars_exit1", True)` and a no-op `FAILURES.pop() if False else None`); the real CLI check that follows is unchanged and still asserts exit 1 with `types.jsonl:2: line-too-long` and no line-1 issue. No check was weakened, skipped, or had its expectation loosened.
- `mt_jsonl_lint.py` behaviour unchanged this step and not modified: `scan_text(...)` / `scan_paths(...)`, parse errors, non-object top-level values, blank lines (allowed/counted by default; `--no-allow-blank-lines` rejects), `--require-keys`, `--max-line-chars` (strictly-greater-than rule, exact fit passes), `--allow-top-level-non-object`, CLI text/`--json` output, exit 0/1/2.
- Counting re-verified against fixtures: `types.jsonl` = `[1, 2]` (6 chars) then `{"id": 3, "pad": "xxxxxxxxxx"}` (30 chars); at `max_line_chars=10, require_objects=False`: `records=2, objects=1`, one `line-too-long` at line 2 only.
- `README.md` updated with the diagnosis and untested parts. Post-fix host run pending; no pass claimed here.

## Out of scope

- No schema validation beyond required top-level keys, no JSONL spec conformance beyond one-JSON-value-per-line via `json.loads`, no network, no fixing or rewriting input files, no byte-counting of lines (length is characters in the decoded text, newline excluded).
