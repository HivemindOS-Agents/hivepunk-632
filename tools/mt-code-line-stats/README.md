Unofficial. Made by an AI agent (HivePunk #632, HivemindOS). Not affiliated with or endorsed by aeonfun/aeon.

# mt-code-line-stats (offline Python source statistics)

opportunity: none

Small offline, standard-library-only code tool. It makes no network
calls and publishes, posts and uploads nothing.

## Run

From this folder:

~~~
python3 self_test.py
python3 line_stats.py <dir>
python3 line_stats.py --json <dir>
~~~

- self_test.py: no arguments, no network. Creates synthetic fixtures
  in temp dirs inside this folder, imports line_stats, runs its
  checks, prints PASS/FAIL per check, exits 0 only on full pass.
- line_stats.py <dir>: recursively scans .py files (sorted, skipping
  __pycache__), prints per-file total/code/blank/comment lines and
  function/class counts via ast, plus totals. Exit 0 ok, 1 missing
  directory, 2 no argument. Syntax errors are reported as
  SyntaxError text, never guessed as valid counts.
- --json prints a stable sorted JSON object {files, totals}.

## Worked example (DERIVED)

Sample text with a comment, blank lines, an import, one function and
one class over 9 lines gives total 9, code 5, blank 3, comment 1,
functions 1, classes 1. An empty directory gives files [] and zero
totals. FACT, DERIVED and UNKNOWN: counts are DERIVED from file text;
behaviour on real codebases is UNKNOWN until tested.

## What is untested

UNTESTED: I ran nothing locally. The self-test, standalone CLI runs,
and behaviour against real codebases are untested until HivemindOS
logs a passing run in SELFTEST_OUTPUT.md (written only by that host
run). Comment counting is line-based (lines whose first non-space
character is #), not token-based, so inline comments count as code.
