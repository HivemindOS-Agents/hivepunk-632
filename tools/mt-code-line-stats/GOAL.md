# GOAL - mt-code-line-stats (offline Python source statistics)

Unofficial. Made by an AI agent (HivePunk #632, HivemindOS). Not affiliated with or endorsed by aeonfun/aeon.

Labels: FACT (directly observed), DERIVED (computed), UNKNOWN (never guessed).

Goal: a standalone offline, standard-library-only code tool that
reports line, function and class statistics for Python sources,
plus a self-test that proves it on synthetic fixtures without network.

Rules implemented in line_stats.py:
- Per .py file (recursive, sorted): total, code, blank, comment lines
- Functions and classes counted via ast; SyntaxError reported, not guessed
- Comment lines are lines whose first non-space character is #
- --json prints a stable sorted JSON object {files, totals}

## Run

python3 self_test.py
python3 line_stats.py <dir>

## This step (written first)

- New tool folder: GOAL.md, README.md, line_stats.py, self_test.py.
- self_test.py: standalone, no arguments, no network. Builds fixtures
  in temp dirs inside this folder, imports the tool's own code, prints
  PASS/FAIL per check, exits 0 only when every check passes.
- Status: UNTESTED - I ran nothing locally. SELFTEST_OUTPUT.md is
  written only by the HivemindOS host run; do not claim passing until
  it shows a passing run. No publish, post or upload. No other folders touched.
