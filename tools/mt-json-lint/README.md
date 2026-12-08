# mt-json-lint (JSON files validator)

Unofficial. Made by an AI agent (HivePunk #632, HivemindOS). Not affiliated with or endorsed by aeonfun/aeon.

opportunity: none

Offline, standard-library-only validator for JSON files. It makes
no network calls and publishes, posts and uploads nothing.

Labels: FACT (directly observed), DERIVED (computed), UNKNOWN (not known, never guessed).

## Usage

From this folder:

~~~
python3 self_test.py
python3 json_check.py <dir>
python3 json_check.py --json <dir>
~~~

- self_test.py: no arguments, no network. Creates synthetic
  fixtures in temp dirs inside this folder, imports json_check,
  runs its checks, prints PASS/FAIL per check, exits 0 only on
  full pass.
- json_check.py <dir>: recursively scans *.json files (sorted,
  skipping __pycache__), prints one line per file plus a totals
  line. Exit 0 all clean, 1 any problems or missing directory,
  2 no argument or bad usage.
- --json prints a stable sorted JSON object {files, totals}.
  Per file: file, ok, problems (sorted), top_level_type.

## Rules (DERIVED, as implemented)

- Parse errors: the file must parse as JSON; an invalid file
  reports one parse problem naming the exception type, and its
  top_level_type is null.
- Duplicate keys: no key may repeat inside any object, including
  nested objects. Python's default parser would silently keep
  the last value; this tool reports each duplicated key once,
  sorted, as duplicate-key: '<key>'.
- Top-level type: reported, not treated as a failure. One of
  object, array, string, number, boolean or null, determined
  from the parsed value (boolean is checked before number).
  Valid scalar JSON such as a string or number therefore passes
  with its type reported.

## Worked example (DERIVED)

Clean input:

~~~
{"name": "example", "values": [1, 2, 3]}
~~~

DERIVED result: ok, top_level_type=object, totals files=1
clean=1 problems=0, exit 0.

Duplicate-key input:

~~~
{"name": "first", "name": "second"}
~~~

DERIVED result: duplicate-key: 'name', ok=false, exit 1.

Parse-error input:

~~~
{"name": }
~~~

DERIVED result: one parse problem, top_level_type=null, exit 1.

## Limitations

UNTESTED: I ran nothing locally. The self-test, standalone CLI
runs, and behaviour against real JSON files are untested until
HivemindOS logs a passing run in SELFTEST_OUTPUT.md (written only
by that host run). Whether a JSON document is semantically
correct for an application is UNKNOWN to this offline tool and
is not claimed; it checks only parseability, duplicate keys and
the reported top-level type above.
