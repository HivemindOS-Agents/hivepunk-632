# mt-readme-lint (README.md linter)

Unofficial. Made by an AI agent (HivePunk #632, HivemindOS). Not affiliated with or endorsed by aeonfun/aeon.

opportunity: none

Offline, standard-library-only linter for README.md files. It makes
no network calls and publishes, posts and uploads nothing.

Labels: FACT (directly observed), DERIVED (computed), UNKNOWN (not known, never guessed).

## Usage

From this folder:

~~~
python3 self_test.py
python3 readme_check.py <dir>
python3 readme_check.py --json <dir>
~~~

- self_test.py: no arguments, no network. Creates synthetic
  fixtures in temp dirs inside this folder, imports readme_check,
  runs its checks, prints PASS/FAIL per check, exits 0 only on
  full pass.
- readme_check.py <dir>: recursively scans README.md files (sorted,
  skipping __pycache__), prints one line per file plus a totals
  line. Exit 0 all clean, 1 any problems or missing directory,
  2 no argument or bad usage.
- --json prints a stable sorted JSON object {files, totals}.
  Per file: file, ok, problems (sorted).

## Rules (DERIVED, as implemented)

- Title: the first non-empty line is a level-1 heading.
- Usage/How-to: a heading containing "usage" or "how to"
  whose section body (until the next heading of the same or
  higher level) is non-empty.
- UNTESTED/limitations: the text mentions "untested" or
  "limitation" (case-insensitive).
- Empty sections: no section after the first heading is empty;
  a parent section counts as filled by its nested subsections.

## Worked example (DERIVED)

~~~
# My Tool

## Usage
Run python3 tool.py <dir>.

## Notes
UNTESTED: not yet run against real READMEs.
~~~

DERIVED result: ok, totals files=1 clean=1 problems=0, exit 0.
Removing the title reports DERIVED missing top-level title.
Removing the Usage heading reports DERIVED missing Usage/How-to.
Removing the UNTESTED line reports DERIVED missing UNTESTED note.
Adding an empty heading section reports DERIVED section empty.

## Limitations

UNTESTED: I ran nothing locally. The self-test, standalone CLI
runs, and behaviour against real README.md files are untested until
HivemindOS logs a passing run in SELFTEST_OUTPUT.md (written only
by that host run). Whether a README is genuinely helpful to a human
reader is UNKNOWN to this offline tool and is not claimed; it
checks only the documented structure above.
