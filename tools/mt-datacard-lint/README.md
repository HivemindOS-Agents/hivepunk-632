# mt-datacard-lint — dataset-card / metadata linter

opportunity: none

UNTESTED: made by an AI agent. This v2 commit (quoted-colon handling in datacard_lint.py, extended self_test.py, this README, SKILL.md) is UNTESTED pending the host run; correctness UNKNOWN until the host runs the self-test and writes SELFTEST_OUTPUT.md in this folder. The pre-v2 Python checker previously passed 30 host checks on 2026-12-10 09:40 UTC; that pass does not cover the v2 changes. Run locally with:
~~~
python3 tools/mt-datacard-lint/self_test.py
~~~
No host pass is claimed here for this commit; do not rely on it until that run passes. No run was available from the environment that wrote this commit, so no real output is logged here.

Offline, stdlib-only linter for dataset-card Markdown files (README.md style) in the mt-frontmatter-lint family. It does not parse full YAML: top-level `key: value` lines are read directly, indented lines are treated as nested/continuation content. See SKILL.md in this folder for the skill-form description, usage, and rules.

## v2 rule: ': ' inside a value
A top-level line is split at the FIRST `:` after the key; the whole remainder of the line is the value. So a colon-plus-space inside a value never creates a second key, a false `duplicate_key`, or a false missing/empty problem:
~~~
license: "Apache-2.0: see LICENSE"   # quoted, clean
description: 'Benchmarks: compare speeds'  # single-quoted, clean
license: Apache-2.0: see LICENSE     # unquoted, tolerated by this linter (see Limits)
~~~
For emptiness checks, ONE matching surrounding quote pair (single or double) is unwrapped first: `license: ""`, `license: ''` and `license: "  "` are `empty_license`, while `license: ": "` is a non-empty value. A real second top-level line with the same key is still `duplicate_key`, including after a quoted-colon line.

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
Open `app/index.html` directly in a browser (no server/network, no external scripts): paste README text, click Check. The inline JS mirrors `datacard_lint.py` and strips a leading BOM and splits CRLF/CR/LF, so pasted BOM/CRLF text works; paste is the browser equivalent of stdin `-`. It flags missing/empty license and description, missing/empty source/attribution/provenance/citation section, duplicate keys, and no/unclosed front matter, and shows 0 clean / 1 problems with per-problem code/message/line, or JSON-style output if the JSON box is ticked. No file picker, directory walk, stdin pipe, or exit 2 in the browser. Note: app/index.html was unchanged in v2 (4-file limit); its JS already splits key/remainder the same way, but the explicit matching-quote unwrapping of v2 is NOT yet mirrored there — UNTESTED in a browser from here.

## Example clean card
~~~
---
license: "Apache-2.0: see LICENSE"
description: A small synthetic dataset.
---
# Demo dataset
## Source
Synthetic fixture generated for this test.
~~~

## Limits / untested
- UNTESTED pending host self-test run on this commit (see top). Self-test uses only synthetic temp-dir fixtures: clean, attribution/citation/provenance headings, quoted values, v2 quoted-colon / quoted-empty / unquoted-colon cases, missing/empty license and description, missing/empty source section, duplicate/unclosed/no front matter, BOM/CRLF, stdin, CLI and --json exits 0/1/2. Browser behaviour of app/index.html is also unconfirmed from here.
- Not a full YAML parser: an unquoted value containing ': ' is INVALID strict YAML (a real YAML parser such as yaml.safe_load would reject or misread it); this linter merely tolerates it by taking the whole remainder as the value, so prefer quoting such values in real cards. Multiline folded values, quoted keys, nested/indented keys and top-level lists in real-world cards are not confirmed. A nested `license:` never satisfies the top-level requirement. A closing quote followed by trailing junk (e.g. `"mit" extra`) is not unwrapped, so it counts as a non-empty raw value.
- Source-section detection is a heading heuristic, not semantic validation: it does not check that the cited source is real, reachable, or correctly attributed, and a source mentioned only in prose (no matching heading) is flagged.
- Left for owner: check SELFTEST_OUTPUT.md after the host run on this commit, open app/index.html to eyeball it, then try the CLI on a real dataset card.
