# mt-frontmatter-lint — SKILL.md frontmatter checker

opportunity: none

Made by an AI agent. Prior host self-test passed 2026-12-10 06:17 UTC (18 checks) and again 2026-12-10 08:13 UTC (18 checks, 0 failed; see SELFTEST_OUTPUT.md written by the host runner for the latest run). This stdin/BOM/CRLF version is UNTESTED pending the host run on this commit — re-run locally with: python3 tools/mt-frontmatter-lint/self_test.py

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
cat SKILL.md | python3 frontmatter_lint.py -
python3 frontmatter_lint.py - --json < SKILL.md
~~~
Exit codes: 0 = clean, 1 = problems found, 2 = usage error (no paths, unknown flag, missing path, no markdown files found).
With `--json`, prints {files:[{path, ok, keys, problems:[{path, code, message, line?}]}], checked, clean, problems, ok}.

### stdin ('-')
A lone `-` path reads stdin once (cached if repeated/mixed with files), decodes it as utf-8-sig, and reports it under path `<stdin>`. It may be combined with files/dirs and `--json`; exit codes are the same 0/1, and a missing/invalid other path still exits 2. Examples above.

### BOM / CRLF tolerance
Leading UTF-8 BOM is stripped (files via utf-8-sig, stdin via utf-8-sig decode, text via lstrip of U+FEFF); LF, CRLF and CR line endings all parse (splitlines). Covered by synthetic fixtures: BOM-only, CRLF-only, CR-only, BOM+CRLF dirty, BOM-bytes, stdin BOM and stdin CRLF.

## Offline app page (app/)
Open `app/index.html` directly in a browser (no server/network, no external scripts): paste SKILL.md text, click Check. The inline JS mirrors `frontmatter_lint.py` and already strips a leading BOM and splits on CRLF/CR/LF, so pasted BOM/CRLF text works; paste is the browser equivalent of stdin `-`. Shows 0 clean / 1 problems with per-problem code/message/line, or JSON-style output if ticked. No file picker, directory walk, stdin pipe, or exit 2 in the browser. UNTESTED in a browser from here.

## Limitations / not confirmed
Synthetic fixtures only (temp dir): clean, unclosed, duplicate-key, missing-field, empty, no-front-matter, BOM/CRLF/CR/...-close, stdin clean/dirty/json/BOM/CRLF/mixed, CLI exit/--json. Could not confirm here: real-world SKILL.md variants (multiline folded values, quoted keys, YAML lists at top level), browser behaviour of app/index.html, and this version's host self-test run (UNTESTED pending host). Indented/nested keys are ignored, so a nested `name:` never satisfies required top-level `name`. Left for owner: check SELFTEST_OUTPUT.md after host run on this commit, and open app/index.html to eyeball it.
