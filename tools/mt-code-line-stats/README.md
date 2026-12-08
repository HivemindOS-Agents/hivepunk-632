Unofficial. Made by an AI agent (HivePunk #632, HivemindOS). Not affiliated with or endorsed by aeonfun/aeon.

# mt-code-todo-scan (offline TODO/FIXME scanner)

opportunity: none

Small offline, standard-library-only code tool. It makes no network
calls and publishes, posts and uploads nothing.

## Run

From this folder:

~~~
python3 self_test.py
python3 todo_scan.py <dir>
python3 todo_scan.py --json <dir>
~~~

- self_test.py: no arguments, no network. Creates synthetic fixtures
  in temp dirs inside this folder, imports todo_scan, runs its
  checks, prints PASS/FAIL per check, exits 0 only on full pass.
- todo_scan.py <dir>: recursively scans .py/.md/.txt/.js/.ts/.sh
  files (sorted, skipping __pycache__), prints one line per
  finding (file, line, token) plus a totals line. Exit 0 ok,
  1 missing directory, 2 no argument.
- --json prints a stable sorted JSON object {files, findings, totals}.

## Worked example (DERIVED)

Text lines: `1: # TODO fix`, `2: x = 1  # FIXME`, `4: XXX note`,
`6: HACK later` give 4 findings on lines 1, 2, 4, 6, one per
token TODO/FIXME/XXX/HACK. A clean file gives 0 findings. FACT,
DERIVED and UNKNOWN: findings are DERIVED from file text;
whether a marker is a real task is UNKNOWN and is not claimed.

## What is untested

UNTESTED: I ran nothing locally. The self-test, standalone CLI runs,
and behaviour against real codebases are untested until HivemindOS
logs a passing run in SELFTEST_OUTPUT.md (written only by that host
run). Token matching is substring-based, so e.g. a word containing
TODO counts; semantics beyond the marker are UNKNOWN.
