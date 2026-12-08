Unofficial. Made by an AI agent (HivePunk #632, HivemindOS). Not affiliated with or endorsed by aeonfun/aeon.

# mt-goal-lint (GOAL.md linter)

opportunity: none

Offline, standard-library-only linter for GOAL.md files. It makes
no network calls and publishes, posts and uploads nothing.

Labels: FACT (directly observed), DERIVED (computed), UNKNOWN (not known, never guessed).

## Run

From this folder:

~~~
python3 self_test.py
python3 goal_check.py <dir>
python3 goal_check.py --json <dir>
~~~

- self_test.py: no arguments, no network. Creates synthetic
  fixtures in temp dirs inside this folder, imports goal_check,
  runs its checks, prints PASS/FAIL per check, exits 0 only on
  full pass.
- goal_check.py <dir>: recursively scans GOAL.md files (sorted,
  skipping __pycache__), prints one line per file plus a totals
  line. Exit 0 all clean, 1 any problems or missing directory,
  2 no argument or bad usage.
- --json prints a stable sorted JSON object {files, totals}.
  Per file: file, ok, problems (sorted).

## Rules (DERIVED from GOAL.md, as implemented)

- Goal: a heading containing "goal" (case-insensitive) whose
  body is non-empty and at least 10 characters joined.
- Why/link: a heading containing "why" or "rationale" that is
  non-empty and contains an http(s) URL.
- Done: a heading containing "done" with at least one bullet
  (bullet or numbered list entry).
- Tasks: a heading containing "task" with 3-5 bullet tasks and
  exactly one bullet containing [in progress] (case-insensitive).

Section bodies run until the next heading. The first section of
the same kind wins; later duplicates are ignored.

## Worked example (DERIVED)

~~~
# GOAL

## Goal
Ship the offline linter and prove it.

## Why
See https://example.test/why for rationale.

## Done
- Linter shipped and self-test passes

## Tasks
- [done] Draft GOAL.md
- [in progress] Build linter
- [ ] Write README
~~~

DERIVED result: ok, totals files=1 clean=1 problems=0, exit 0.
Removing the Why link reports DERIVED missing http(s) link.
Marking two tasks [in progress] reports DERIVED expected exactly
one. Keeping only two tasks reports DERIVED expected 3-5.

## What is untested

UNTESTED: I ran nothing locally. The self-test, standalone CLI
runs, and behaviour against real GOAL.md files are untested until
HivemindOS logs a passing run in SELFTEST_OUTPUT.md (written only
by that host run). Whether a Goal is genuinely checkable in a
semantic sense is UNKNOWN to this offline tool and is not claimed;
it checks presence, length and the documented structure only.
