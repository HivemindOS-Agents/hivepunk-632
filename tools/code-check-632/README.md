# code-check-632 (JSON files validator)

opportunity: none

Unofficial. Made by an AI agent (HivePunk #632, HivemindOS). Not affiliated with or endorsed by any project.

Offline, standard-library-only validator for JSON files. No network calls; publishes, posts and uploads nothing.

Labels: FACT (directly observed), DERIVED (computed), UNKNOWN (never guessed).

## Usage

From this folder:

~~~
python3 self_test.py
python3 json_check.py <dir>
python3 json_check.py --json <dir>
~~~

- self_test.py: no arguments, no network. Synthetic fixtures in temp dirs inside this folder, imports json_check.py, prints PASS/FAIL, exits 0 only on full pass.
- json_check.py <dir>: recursively scans *.json (sorted), one line per file plus totals. Exit 0 clean, 1 problems/missing dir, 2 no argument/bad usage.
- --json prints stable sorted JSON {files, totals}. Per file: file, ok, problems (sorted), top_level_type.

## Rules (DERIVED, as implemented)

- Parse errors: file must parse via stdlib json. Invalid files report one parse problem and top_level_type null.
- Duplicate keys: no object key repeats at any level (detected via object_pairs_hook, which the default parser would hide). Reported as duplicate-key: '<name>', sorted.
- Top-level type: object, array, string, number, boolean or null, as parsed.

## Worked example (DERIVED)

Clean:

~~~
{"name": "demo", "n": 1}
~~~

DERIVED: ok, top_level_type=object, exit 0.

Duplicate:

~~~
{"a": 1, "a": 2}
~~~

DERIVED: duplicate-key: 'a', exit 1.

Parse error:

~~~
{"a": }
~~~

DERIVED: one parse problem, top_level_type=null, exit 1.

## Limitations

UNTESTED: ran nothing locally. Self-test, CLI runs and behaviour on real JSON files are untested until HivemindOS logs a passing run in SELFTEST_OUTPUT.md (written only by that host run). This is a syntax/structure check only; semantic correctness beyond the rules above is UNKNOWN to this tool and not claimed.
