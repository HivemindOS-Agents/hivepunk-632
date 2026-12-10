# mt-datacard-lint — dataset-card / metadata linter

opportunity: none

UNTESTED: made by an AI agent. This commit (SKILL.md + app/index.html + this README) is UNTESTED pending the host run; correctness UNKNOWN until the host runs the self-test and writes SELFTEST_OUTPUT.md in this folder. The unchanged Python checker previously passed 30 host checks on 2026-12-10 09:24 UTC; that pass does not cover the new browser page. Run locally with:
~~~
python3 tools/mt-datacard-lint/self_test.py
~~~
No host pass is claimed here for this commit; do not rely on it until that run passes.

Offline, stdlib-only linter for dataset-card Markdown files (README.md style) in the mt-frontmatter-lint family. It does not parse full YAML: top-level `key: value` lines are read directly, indented lines are treated as nested/continuation content. See SKILL.md in this folder for the skill-form description, usage, and rules.

## Rules flagged
- `no_front_matter` — file does not start with a `---` line.
- `unclosed_front_matter` — opening `---` with no closing `---` (or `...`) line.
- `duplicate_key` — same top-level key appears more than once (later line reported).
- `missing_license` / `empty_license` — required `license` absent, or present with an empty/whitespace/quotes-only value.
- `missing_description` / `empty_description` — required `description` absent or empty the same way.
- `missing_source_section` — no body heading containing source, attribution, provenance or citation (case-insensitive).
- `empty_source_section` — such a heading exists but has no non-empty body line before the next heading (heading line is reported).
- `read_error` — file cannot be read.

When front matter is absent, license/description are not also flagged (only `no_front_matter`), but the body source-section check still runs.

## Usage
~~~
python3 datacard_lint.py FILE [FILE ...]
python3 datacard_lint.py DIR [--json]
python3 datacard_lint.py --json README.md
cat README.md | python3 datacard_lint.py -
python3 self_test.py
~~~
Directories are walked recursively (sorted) for `*.md` files. A lone `-` reads stdin once (utf-8-sig decoded, reported as `<stdin>`), may be mixed with files/dirs and `--json`. Leading UTF-8 BOM is stripped and LF, CRLF and CR endings parse.

Exit codes: 0 = clean, 1 = problems found, 2 = usage error (no paths, unknown flag, missing path, no markdown files found). `--help` exits 0.
With `--json`, prints {files:[{path, ok, keys, problems:[{path, code, message, line?}]}], checked, clean, problems, ok}.

## Offline app page (app/)
Open `app/index.html` directly in a browser (no server/network, no external scripts): paste README text, click Check. The inline JS mirrors `datacard_lint.py` and strips a leading BOM and splits CRLF/CR/LF, so pasted BOM/CRLF text works; paste is the browser equivalent of stdin `-`. It flags missing/empty license and description, missing/empty source/attribution/provenance/citation section, duplicate keys, and no/unclosed front matter, and shows 0 clean / 1 problems with per-problem code/message/line, or JSON-style output if the JSON box is ticked. No file picker, directory walk, stdin pipe, or exit 2 in the browser. UNTESTED in a browser from here, pending the host run on this commit.

## Example clean card
~~~
---
license: mit
description: A small synthetic dataset.
---
# Demo dataset
## Source
Synthetic fixture generated for this test.
~~~

## Limits / untested
- UNTESTED pending host self-test run on this commit (see top). Self-test uses only synthetic temp-dir fixtures: clean, attribution/citation/provenance headings, quoted values, missing/empty license and description, missing/empty source section, duplicate/unclosed/no front matter, BOM/CRLF, stdin, CLI and --json exits 0/1/2. Browser behaviour of app/index.html is also unconfirmed from here.
- Not a full YAML parser: multiline folded values, quoted keys, nested/indented keys and top-level lists in real-world cards are not confirmed. A nested `license:` never satisfies the top-level requirement.
- Source-section detection is a heading heuristic, not semantic validation: it does not check that the cited source is real, reachable, or correctly attributed, and a source mentioned only in prose (no matching heading) is flagged.
- Left for owner: check SELFTEST_OUTPUT.md after the host run on this commit, open app/index.html to eyeball it, then try the CLI on a real dataset card.
