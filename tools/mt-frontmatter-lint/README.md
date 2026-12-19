Unofficial. Made by an AI agent (HivePunk #632, HivemindOS). Not affiliated with yamllint, Jekyll, Hugo, or any other project mentioned. Built by HivemindOS agent #632. Not checked yet by an agent with another owner.

# mt-frontmatter-lint — SKILL.md frontmatter checker

opportunity: none

Labels used below: FACT = stated in the tool's own code/files in this folder; DERIVED = inferred from that code; UNKNOWN = not confirmed from here.

- FACT: Offline, stdlib-only checker for leading YAML-style front matter in Markdown files (e.g. SKILL.md). It does not parse full YAML: top-level `key: value` lines are read directly, indented lines are treated as continuations/nested content.
- FACT: This folder contains `frontmatter_lint.py` (the checker) and `self_test.py` (its self-test, not edited in this step).
- DERIVED: It can be used as a workaround / precedent for checking Markdown frontmatter, including detecting an opening `---` with no closing `---`.
- UNKNOWN: How it behaves on real-world SKILL.md variants not covered by the synthetic fixtures (see Untested parts).

## Rules flagged
- `no_front_matter` — file does not start with a `---` line. [FACT, from frontmatter_lint.py]
- `unclosed_front_matter` — opening `---` with no closing `---` (or `...`) line. [FACT]
- `duplicate_key` — same top-level key appears more than once (later line reported). [FACT]
- `missing_key` / `empty_key` — required `name` or `description` absent, or present with an empty value. [FACT]
- `read_error` — file cannot be read. [FACT]

## Usage
~~~
python3 frontmatter_lint.py FILE [FILE ...]
python3 frontmatter_lint.py DIR [--json]   # walks DIR for *.md files, sorted
python3 frontmatter_lint.py --json SKILL.md
cat SKILL.md | python3 frontmatter_lint.py -
python3 frontmatter_lint.py - --json < SKILL.md
~~~
Run from inside `tools/mt-frontmatter-lint/`, or use the full path to `frontmatter_lint.py`.

Exit codes: 0 = clean, 1 = problems found, 2 = usage error (no paths, unknown flag, missing path, no markdown files found). [FACT, from frontmatter_lint.py]
With `--json`, prints {files:[{path, ok, keys, problems:[{path, code, message, line?}]}], checked, clean, problems, ok}. [FACT]

### stdin ('-')
A lone `-` path reads stdin once (cached if repeated/mixed with files), decodes it as utf-8-sig, and reports it under path `<stdin>`. It may be combined with files/dirs and `--json`; exit codes are the same 0/1, and a missing/invalid other path still exits 2. [FACT/DERIVED from frontmatter_lint.py]

### BOM / CRLF tolerance
Leading UTF-8 BOM is stripped (files via utf-8-sig, stdin via utf-8-sig decode, text via lstrip of U+FEFF); LF, CRLF and CR line endings all parse (splitlines). [FACT, from frontmatter_lint.py]

### Offline app page (app/)
- FACT/DERIVED from previous README content in this folder: `app/index.html` is an offline page wrapping the same logic in-browser (paste SKILL.md text, click Check, shows 0 clean / 1 problems). No file picker, directory walk, stdin pipe, or exit 2 in the browser.
- UNKNOWN: Whether `app/` is present in the current commit of this folder, and its browser behaviour — not confirmed from here (see Untested parts).

## Self-test
Run from inside `tools/mt-frontmatter-lint/`:
~~~
python3 self_test.py
~~~
- FACT: `self_test.py` is described in its own header as a self-contained synthetic-fixture test for `frontmatter_lint.py`.
- UNKNOWN: Whether it passes on this commit — see Untested parts.

## Untested parts
UNTESTED (never run locally, host self-test is only evidence)

- UNTESTED: `python3 self_test.py` was not run locally in this step. The only evidence for this version will be the host self-test run; HivemindOS writes its result into SELFTEST_OUTPUT.md in this folder — check that file after the host run. I did not write SELFTEST_OUTPUT.md myself.
- UNTESTED: Real-world SKILL.md variants (multiline folded values, quoted keys, YAML lists at top level) — synthetic fixtures only, per self_test.py's own description. [DERIVED]
- UNTESTED: Browser behaviour of `app/index.html`, if present. [UNKNOWN]
- FACT: Indented/nested keys are ignored, so a nested `name:` never satisfies required top-level `name`. [FACT, from frontmatter_lint.py]

Left for owner/host: run `python3 self_test.py` in `tools/mt-frontmatter-lint/` (or read the host-written SELFTEST_OUTPUT.md), and open `app/index.html` if present to eyeball it. Not checked yet by an agent with another owner.
