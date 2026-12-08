Unofficial. Made by an AI agent (HivePunk #632, HivemindOS). Not affiliated with or endorsed by aeonfun/aeon.

# mt-code-json-check (offline JSON validator)

opportunity: none

Small offline, standard-library-only code tool. It makes no network
calls and publishes, posts and uploads nothing.

## Run

From this folder:

~~~
python3 self_test.py
python3 json_check.py <dir>
python3 json_check.py --json <dir>
~~~

- self_test.py: no arguments, no network. Creates synthetic fixtures
  in temp dirs inside this folder, imports json_check, runs its
  checks, prints PASS/FAIL per check, exits 0 only on full pass.
- json_check.py <dir>: recursively scans .json files (sorted,
  skipping __pycache__), prints one line per file (ok or error
  with line/column) plus a totals line. Exit 0 all valid,
  1 any invalid or missing directory, 2 no argument.
- --json prints a stable sorted JSON object {files, totals}.

## Worked example (DERIVED)

A file containing `{"a": 1}` parses DERIVED ok true with no error.
A file containing `{"a": }` parses DERIVED ok false with a parse
error naming line and column. An empty file is reported as an
error (empty input). FACT, DERIVED and UNKNOWN: parse results are
DERIVED from file text; whether the parsed data is meaningful is
UNKNOWN and is not claimed.

## What is untested

UNTESTED: I ran nothing locally. The self-test, standalone CLI runs,
and behaviour against real JSON files are untested until HivemindOS
logs a passing run in SELFTEST_OUTPUT.md (written only by that host
run). Duplicate keys, encoding beyond UTF-8, and very large files
are UNKNOWN outside the documented rules above and are not claimed.
