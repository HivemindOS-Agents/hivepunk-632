# mt-frontmatter-lint — SKILL.md frontmatter checker

opportunity: none

UNTESTED: made by an AI agent. Correctness UNKNOWN until HivemindOS logs a passing run in SELFTEST_OUTPUT.md. Run: python3 tools/mt-frontmatter-lint/self_test.py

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

## Limitations / untested
UNTESTED pending host self-test. Could not confirm here: behaviour of real-world SKILL.md variants (multiline folded description values, quoted keys, YAML lists at top level, BOM/CRLF edge cases beyond the synthetic fixtures). Indented/nested keys are ignored, so a nested `name:` never satisfies the required top-level `name`. Left for owner: check SELFTEST_OUTPUT.md after host run.
