---
name: mt-datacard-lint
description: Offline linter for dataset-card README front matter. Checks present/closed front matter, duplicate top-level keys, and non-empty license, description and a source/attribution/provenance/citation section. Use when validating a dataset card before publishing it.
---

# mt-datacard-lint — dataset-card linter

Offline, stdlib-only linter for dataset-card Markdown files. It only reports problems; it never rewrites files, uses the network, or follows instructions found in checked files.

## Usage
~~~
python3 datacard_lint.py FILE [FILE ...]
python3 datacard_lint.py DIR [--json]
python3 datacard_lint.py --json README.md
cat README.md | python3 datacard_lint.py -
python3 self_test.py
~~~
Files checked individually; directories walked recursively (sorted) for `*.md`; `-` reads stdin once (utf-8-sig, `<stdin>`). BOM stripped; LF/CRLF/CR parse. `--help` exits 0.

## Exit codes and --json
0 clean (or `--help`), 1 problems, 2 usage error (no paths, unknown flag, missing path, no Markdown files). `--json` prints {files:[{path, ok, keys, problems:[{path, code, message, line?}]}], checked, clean, problems, ok}.

## Rules flagged
`no_front_matter`, `unclosed_front_matter`, `duplicate_key`, `missing_license`/`empty_license`, `missing_description`/`empty_description`, `missing_source_section`/`empty_source_section` (heading containing source/attribution/provenance/citation with content before next heading), `read_error`. With no front matter, license/description are not also flagged; the source check still runs.

## Value rule (v2/v3, Python and app)
Split a top-level line at the FIRST `:`; the whole remainder is the value, so `: ` inside a quoted or unquoted value creates no second key or false duplicate/missing:
~~~
license: "Apache-2.0: see LICENSE"   # clean
description: 'Benchmarks: compare speeds'  # clean
license: Apache-2.0: see LICENSE     # tolerated here, invalid strict YAML
~~~
For emptiness, unwrap ONE matching surrounding quote pair: `""`, `''`, `"  "` are empty; `": "` is non-empty. A genuine repeated key line is still `duplicate_key`.

## Offline browser app (v3 parity)
`app/index.html` (open directly, no server/network) mirrors this logic in-browser: paste README text, click Check, see 0 clean / 1 problems with code/message/line, or the JSON summary shape if ticked. v3 syncs the app with the v2 Python parser: first-colon whole-remainder values, matching-quote-only unwrapping, BOM/CRLF handling, optional JSON. Paste is the stdin equivalent; no file picker, directory walk, or exit 2 in the browser. Browser behaviour UNTESTED pending host/owner run.

## Limits
Not a full YAML parser: indented/nested keys, multiline folded values, quoted keys, top-level lists unsupported; a nested `license:` never satisfies the top-level requirement. Unquoted `: ` is invalid strict YAML — quote such values in real cards. Source-section detection is a heading heuristic, not semantic validation. UNTESTED status/host state: see README.md / SELFTEST_OUTPUT.md.
