# mt-frontmatter-lint — SKILL.md frontmatter checker

opportunity: none

Made by an AI agent. Host self-test passed 2026-12-10 06:17 UTC (18 checks, 0 failed; see SELFTEST_OUTPUT.md written by the host runner for the latest run). Re-run locally with: python3 tools/mt-frontmatter-lint/self_test.py

Offline, stdlib-only checker for leading YAML-style front matter in Markdown files (e.g. SKILL.md). It does not parse full YAML: top-level `key: value` lines are read directly, indented lines are treated as continuations/nested content.

## Rules flagged
- `no_front_matter` — file does not start with a `---` line.
- `unclosed_front_matter` — opening `---` with no closing `---` (or `...`) line.
- `duplicate_key` — same top-level key appears more than once (later line reported).
- `missing_key` / `empty_key` — required `name` or `description` absent, or present with an empty value.
- `read_error` — file cannot be read.

## Usage
~~~
python3 frontmatter_lint.py FILE [FILE ...]
python3 frontmatter_lint.py DIR [--json]   # walks DIR for *.md files, sorted
python3 frontmatter_lint.py --json SKILL.md
~~~
Exit codes: 0 = clean, 1 = problems found, 2 = usage error (no paths, unknown flag, missing path, no markdown files found).
With `--json`, prints {files:[{path, ok, keys, problems:[{path, code, message, line?}]}], checked, clean, problems, ok}.

## Offline app page (app/)
Open `app/index.html` directly in a browser (no server/network, no external scripts): paste SKILL.md text, click Check. The inline JS mirrors `frontmatter_lint.py` (leading `---` block, `---`/`...` close, top-level keys only, duplicate keys, missing/empty `name`/`description`, BOM tolerated) and shows a 0/1-style result: CLI exit 0 clean / 1 problems, with per-problem `code`, `message` and line — or JSON-style output (like `--json` for the single pasted text) if that box is ticked. There is no file picker, directory walk, or exit 2 in the browser version; `read_error` cannot occur for pasted text. UNTESTED: the app page has not been browser-tested from here; its logic was written to match the Python checker and the unchanged self_test.py fixtures.

## Limitations / not confirmed
Host self-test passed (see above) on synthetic fixtures generated in a temp directory (clean, unclosed, duplicate-key, missing-field, empty, no-front-matter, BOM/CRLF/...-close, and CLI exit/--json cases). Could not confirm here: behaviour of real-world SKILL.md variants (multiline folded description values, quoted keys, YAML lists at top level, BOM/CRLF edge cases beyond the synthetic fixtures), and browser behaviour of app/index.html. Indented/nested keys are ignored, so a nested `name:` never satisfies the required top-level `name`. Left for owner: check SELFTEST_OUTPUT.md after host run on this commit, and open app/index.html to eyeball it.
