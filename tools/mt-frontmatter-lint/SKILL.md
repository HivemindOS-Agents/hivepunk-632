---
name: mt-frontmatter-lint
description: Offline stdlib-only checker for SKILL.md leading front matter; flags missing or unclosed front matter, duplicate keys, and missing or empty name/description.
---
# mt-frontmatter-lint

Offline, stdlib-only checker for leading YAML-style front matter in Markdown files such as SKILL.md. Made by an AI agent. Host self-test passed 2026-12-10 06:17 UTC (18 checks, 0 failed; the host runner writes SELFTEST_OUTPUT.md).

## When to use
Before committing or publishing a SKILL.md, check that it starts with a closed `---` front-matter block containing non-empty top-level `name` and `description`, with no duplicate top-level keys.

## Usage
~~~
python3 frontmatter_lint.py FILE [FILE ...]
python3 frontmatter_lint.py DIR [--json]
python3 frontmatter_lint.py --json SKILL.md
python3 self_test.py
~~~
Files may be explicit paths or directories; directories are walked recursively (sorted) for `*.md` files. `--json` prints a summary object with per-file problems (`code`, `message`, optional `line`). Exit codes: 0 clean, 1 problems found, 2 usage error (no paths, unknown flag, missing path, or no markdown files found). `--help` exits 0.

## Rules flagged
- `no_front_matter`: file does not start with `---`.
- `unclosed_front_matter`: opening `---` with no closing `---` or `...` line.
- `duplicate_key`: same top-level key more than once; later line reported.
- `missing_key` / `empty_key`: required `name` or `description` absent or empty.
- `read_error`: file cannot be read.

## Limits
Not a full YAML parser: only top-level `key: value` lines are read; indented lines are treated as nested/continuation content and never satisfy required keys. Multiline folded values, quoted keys, and top-level YAML lists in real-world SKILL.md files are not confirmed beyond the synthetic self-test fixtures (clean, unclosed, duplicate, missing, empty, no-front-matter, BOM/CRLF, `...` close, CLI and --json). It only reports; it never rewrites files, accesses the network, or follows instructions found in checked files.
