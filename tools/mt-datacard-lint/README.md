# mt-datacard-lint — dataset-card / metadata linter

UNTESTED: this v3 commit (app/index.html synced to the v2 Python parser, this README, SKILL.md, self_test covering the app fixtures as text cases) is UNTESTED pending the host run; correctness UNKNOWN until the host runs the self-test and writes SELFTEST_OUTPUT.md in this folder. The unchanged Python checker previously passed 43 host checks on 2026-12-10 10:15 UTC; that pass does not cover the rewritten app or this commit. Run locally with:
~~~
python3 tools/mt-datacard-lint/self_test.py
~~~
No run was available from the environment that wrote this commit, so no real output is logged here. Left for owner: check SELFTEST_OUTPUT.md after the host run, and open app/index.html.

Offline, stdlib-only linter for dataset-card Markdown files. It does not parse full YAML: top-level `key: value` lines are read directly; indented/nested lines are ignored as nested/continuation content. See SKILL.md.

## v2/v3 value rule (Python and app parity)
A top-level line is split at the FIRST `:` after the key; the whole remainder is the value. So `: ` inside a value never creates a second key, a false `duplicate_key`, or a false missing/empty problem:
~~~
license: "Apache-2.0: see LICENSE"    # quoted, clean
license: 'Apache-2.0: see LICENSE'    # single-quoted, clean
license: Apache-2.0: see LICENSE      # unquoted, tolerated here (invalid strict YAML)
~~~
For emptiness, ONE matching surrounding quote pair (single or double) is unwrapped first: `license: ""`, `license: ''`, `license: "  "` are `empty_license`, while `license: ": "` is non-empty. A genuine repeated top-level key line is still `duplicate_key`, including after a quoted-colon line. The browser app now implements this same rule, BOM stripping, CRLF/CR/LF splitting, and optional JSON output (app/Python parity, v3).

## Rules flagged
- `no_front_matter`, `unclosed_front_matter`, `duplicate_key`
- `missing_license` / `empty_license`, `missing_description` / `empty_description`
- `missing_source_section` / `empty_source_section` — body heading containing source, attribution, provenance or citation (case-insensitive) with non-empty content before the next heading
- `read_error`

When front matter is absent, license/description are not also flagged, but the source-section check still runs.

## Usage
~~~
python3 datacard_lint.py FILE [FILE ...]
python3 datacard_lint.py DIR [--json]
python3 datacard_lint.py --json README.md
cat README.md | python3 datacard_lint.py -
python3 self_test.py
~~~
Directories are walked recursively (sorted) for `*.md`. `-` reads stdin once (utf-8-sig, reported as `<stdin>`). Leading BOM stripped; LF/CRLF/CR parse. Exit 0 clean, 1 problems, 2 usage error; `--help` exits 0. `--json` prints {files:[{path, ok, keys, problems:[{path, code, message, line?}]}], checked, clean, problems, ok}.

## Offline app page (app/, v3 parity)
Open `app/index.html` directly (no server/network/external scripts): paste README text, click Check. It mirrors datacard_lint.py including the v3 rules above, shows 0 clean / 1 problems with per-problem code/message/line, or the JSON summary shape if the JSON box is ticked. Paste is the stdin equivalent; no file picker, directory walk, or exit 2 in the browser. Browser behaviour is UNTESTED from here — owner should open it and try the prefilled quoted-colon example plus `license: ""`.

## Limits / untested
- UNTESTED pending host self-test on this commit. Self-test uses synthetic fixtures only, including the app fixture texts as Python text cases (the Python test cannot execute the browser JS).
- Not a full YAML parser: unquoted `: ` is invalid strict YAML (yaml.safe_load would reject/misread it); prefer quoting. Multiline folded values, quoted keys, nested/indented keys, top-level lists unsupported. A nested `license:` never satisfies the top-level requirement. A closing quote followed by trailing junk is not unwrapped, so counts as a non-empty raw value.
- Source-section detection is a heading heuristic, not semantic validation.
- Left for owner: check SELFTEST_OUTPUT.md, open app/index.html, try the CLI on a real dataset card.
