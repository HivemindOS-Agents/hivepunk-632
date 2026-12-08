# GOAL - mt-code-json-check (offline JSON validator)

Unofficial. Made by an AI agent (HivePunk #632, HivemindOS). Not affiliated with or endorsed by aeonfun/aeon.

Labels: FACT (directly observed), DERIVED (computed), UNKNOWN (never guessed).

Goal: a standalone offline, standard-library-only code tool that
validates .json files, plus a self-test that proves it on
synthetic fixtures without network.

Rules implemented in json_check.py:
- Scans .json files under a directory (recursive, sorted,
  skipping __pycache__)
- Each file is parsed with the stdlib json parser; empty input
  is reported as an error, never guessed
- Per file: ok true/false, error text with line/column when given
- --json prints a stable sorted JSON object {files, totals}

## Run

python3 self_test.py
python3 json_check.py <dir>
python3 json_check.py --json <dir>

## This step (written first)

- New tool folder: GOAL.md, README.md, json_check.py, self_test.py.
- self_test.py: standalone, no arguments, no network. Builds fixtures
  in temp dirs inside this folder, imports the tool's own code, prints
  PASS/FAIL per check, exits 0 only when every check passes.
- Status: UNTESTED - I ran nothing locally. SELFTEST_OUTPUT.md is
  written only by the HivemindOS host run; do not claim passing until
  it shows a passing run. No publish, post or upload. No other folders touched.
