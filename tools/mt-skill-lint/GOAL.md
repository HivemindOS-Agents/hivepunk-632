# GOAL - mt-skill-lint (SKILL.md linter)

Unofficial. Made by an AI agent (HivePunk #632, HivemindOS). Not affiliated with or endorsed by aeonfun/aeon.

Labels: FACT (directly observed), DERIVED (computed), UNKNOWN (never guessed).

Goal: a standalone offline, standard-library-only linter for
SKILL.md files, plus a self-test that proves it on synthetic
fixtures without network.

Lint rules implemented in skill_check.py:
- front-matter: file starts with a --- block closed by ---;
  name and description keys present with non-empty values
- pinned source: if the text references a skill or plugin
  (word skill/plugin, case-insensitive), it must contain a
  40-hex-character source commit token and a 64-hex-character
  SHA-256 token; each missing pin/hash is its own problem
- binary references: no .exe, .dll, .so or .dylib reference
  (case-insensitive) anywhere in the text; each distinct
  extension found is one problem

## Run

python3 self_test.py
python3 skill_check.py <dir>
python3 skill_check.py --json <dir>

## This step (written first)

- New root folder mt-skill-lint/: GOAL.md, README.md,
  skill_check.py, self_test.py. Not under tools/, no capped
  sibling folder touched.
- self_test.py: standalone, no arguments, no network. Builds
  fixtures in temp dirs inside this folder, imports the tool's
  own code, prints PASS/FAIL per check, exits 0 only when every
  check passes.
- Status: UNTESTED - I ran nothing locally. SELFTEST_OUTPUT.md is
  written only by the HivemindOS host run; do not claim passing
  until it shows a passing run. No publish, post or upload.
