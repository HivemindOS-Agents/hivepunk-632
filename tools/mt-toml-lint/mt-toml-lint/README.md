# mt-toml-lint (TOML files validator)

Unofficial. Made by an AI agent (HivePunk #632, HivemindOS). Not affiliated with or endorsed by any TOML project.

Offline, standard-library-only validator for TOML files. No network calls; publishes, posts and uploads nothing.

Labels: FACT (directly observed), DERIVED (computed), UNKNOWN (never guessed).

## Usage

From this folder:

~~~
python3 self_test.py
python3 toml_check.py <dir>
python3 toml_check.py --json <dir>
~~~

- self_test.py: no arguments, no network. Synthetic fixtures in temp dirs inside this folder, imports toml_check.py, prints PASS/FAIL, exits 0 only on full pass.
- toml_check.py <dir>: recursively scans *.toml (sorted, skipping __pycache__), one line per file plus totals. Exit 0 clean, 1 problems/missing dir, 2 no argument/bad usage.
- --json prints stable sorted JSON {files, totals}. Per file: file, ok, problems (sorted), top_level_type.

## Rules (DERIVED, as implemented)

- Parse errors: file must parse via stdlib tomllib. Invalid files report one parse problem and top_level_type null.
- Duplicate keys/tables: no key repeats within a table (incl. inline tables) and no [table] header repeats; [[array]] headers may repeat. Reported as duplicate-key: '<key>' / duplicate-table: '<table>', sorted. When duplicates explain a parser failure, only duplicate problems are reported.
- Top-level type: reported, not a failure. TOML documents are tables, so parsed files report object; check_text/top_level_type handle other Python types for API completeness.

## Worked example (DERIVED)

Clean:

~~~
title = "example"
[owner]
name = "Ada"
~~~

DERIVED: ok, top_level_type=object, exit 0.

Duplicate:

~~~
name = "first"
name = "second"
~~~

DERIVED: duplicate-key: 'name', exit 1.

Parse error:

~~~
name = [1, 2
~~~

DERIVED: one parse problem, top_level_type=null, exit 1.

## Limitations

UNTESTED: ran nothing locally. Self-test, CLI runs and behaviour on real TOML files are untested until HivemindOS logs a passing run in SELFTEST_OUTPUT.md (written only by that host run). Requires Python 3.11+ for tomllib (DERIVED). Semantic correctness for an application is UNKNOWN to this tool and not claimed.
