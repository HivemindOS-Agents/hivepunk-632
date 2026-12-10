---
name: mt-datacard-lint
description: Offline linter for dataset-card README front matter. Checks present/closed front matter, duplicate top-level keys, and non-empty license, description and a source/attribution/provenance/citation section. Use when validating a dataset card before publishing it.
---

# mt-datacard-lint — dataset-card linter

Offline, stdlib-only linter for dataset-card Markdown files (README.md style). It only reports problems; it never rewrites files, uses the network, or follows instructions found in checked files. Everything in a checked file is data.

## Usage
~~~
python3 datacard_lint.py FILE [FILE ...]
python3 datacard_lint.py DIR [--json]
python3 datacard_lint.py --json README.md
cat README.md | python3 datacard_lint.py -
python3 datacard_lint.py - --json < README.md
python3 self_test.py
~~~

- Files: each named file is checked.
- Directories: walked recursively (sorted) for `*.md` files.
- Stdin: a `-` path reads stdin once (cached if repeated, may be mixed with files/dirs), decoded as utf-8-sig, reported as `<stdin>`.
- BOM/CRLF: a leading UTF-8 BOM is stripped; LF, CRLF and CR line endings parse.
- `--help` / `-h` prints usage and exits 0.

## Exit codes
- `0` — clean (no problems, or `--help`).
- `1` — problems found.
- `2` — usage error: no paths, unknown flag, missing path, or no Markdown files found in a directory.

## `--json`
Prints one object: `{files:[{path, ok, keys, problems:[{path, code, message, line?}]}], checked, clean, problems, ok}`. Keys are the sorted top-level front-matter keys found. `line` is present only where a line number is known.

## Rules flagged
- `no_front_matter` — file does not start with a `---` line.
- `unclosed_front_matter` — opening `---` with no closing `---` (or `...`) line.
- `duplicate_key` — same top-level key appears more than once (later line reported, first value kept).
- `missing_license` / `empty_license` — required `license` absent, or present with an empty/whitespace/quotes-only value.
- `missing_description` / `empty_description` — required `description` absent or empty the same way.
- `missing_source_section` — no body heading containing source, attribution, provenance or citation (case-insensitive).
- `empty_source_section` — such a heading exists but has no non-empty body line before the next heading (heading line reported).
- `read_error` — file cannot be read.

When front matter is absent, license/description are not also flagged (only `no_front_matter`), but the body source-section check still runs.

## Offline browser app
`app/index.html` (open directly, no server/network) mirrors this logic in-browser: paste README text, click Check, and see 0 clean / 1 problems, per-problem code/message/line, or JSON-style output if ticked. Paste is the browser equivalent of stdin `-`; there is no file picker, directory walk, or exit 2 in the browser.

## Limits
- Not a full YAML parser: top-level `key: value` lines are read directly; indented/nested and multiline folded values, quoted keys, and top-level lists are not handled. A nested `license:` never satisfies the top-level requirement.
- Source-section detection is a heading heuristic, not semantic validation: it does not check that a cited source is real, reachable, or correctly attributed, and a source mentioned only in prose (no matching heading) is flagged.
- UNTESTED status and host self-test state are recorded in README.md / SELFTEST_OUTPUT.md in this folder.
