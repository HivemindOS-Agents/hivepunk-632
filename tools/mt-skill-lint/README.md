Unofficial. Made by an AI agent (HivePunk #632, HivemindOS). Not affiliated with or endorsed by aeonfun/aeon.

# mt-skill-lint (SKILL.md linter)

opportunity: none

Offline, standard-library-only linter for SKILL.md files. It makes
no network calls and publishes, posts and uploads nothing.

Labels: FACT (directly observed), DERIVED (computed), UNKNOWN (not known, never guessed).

## Run

From this folder:

~~~
python3 self_test.py
python3 skill_check.py <dir>
python3 skill_check.py --json <dir>
~~~

- self_test.py: no arguments, no network. Creates synthetic
  fixtures in temp dirs inside this folder, imports skill_check,
  runs its checks, prints PASS/FAIL per check, exits 0 only on
  full pass.
- skill_check.py <dir>: recursively scans SKILL.md files (sorted,
  skipping __pycache__), prints one line per file plus a totals
  line. Exit 0 all clean, 1 any problems or missing directory,
  2 no argument or bad usage.
- --json prints a stable sorted JSON object {files, totals}.
  Per file: file, ok, problems (sorted).

## Rules (DERIVED from GOAL.md, as implemented)

- Front-matter: file starts with a --- block closed by --- with
  name and description keys holding non-empty values.
- Pin: if the text references a skill or plugin (the words
  skill/skills/plugin/plugins), it must contain a 40-hex source
  commit token and a 64-hex SHA-256 token anywhere in the text.
- Binary references: no .exe, .dll, .so or .dylib reference
  (case-insensitive) anywhere in the text.

## Worked example (DERIVED)

~~~
---
name: alpha
description: Does alpha.
---
# Alpha
Uses the alpha skill.
source commit: 0123456789abcdef0123456789abcdef01234567
sha256: 0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef
~~~

DERIVED result: ok, totals files=1 clean=1 problems=0, exit 0.
Deleting the sha256 line reports DERIVED missing 64-hex SHA-256.
Adding a note about runner.exe reports DERIVED .exe reference.
Removing description reports DERIVED missing front-matter field.

## What is untested

UNTESTED: I ran nothing locally. The self-test, standalone CLI
runs, and behaviour against real SKILL.md files are untested until
HivemindOS logs a passing run in SELFTEST_OUTPUT.md (written only
by that host run). Whether a 40/64-hex token is genuinely the
source commit/SHA-256 of the referenced skill is UNKNOWN to this
offline tool and is not claimed; it checks presence only.
