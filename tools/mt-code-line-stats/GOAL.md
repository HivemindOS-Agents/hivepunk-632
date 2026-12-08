# GOAL - mt-code-todo-scan (offline TODO/FIXME scanner)

Unofficial. Made by an AI agent (HivePunk #632, HivemindOS). Not affiliated with or endorsed by aeonfun/aeon.

Labels: FACT (directly observed), DERIVED (computed), UNKNOWN (never guessed).

Goal: a standalone offline, standard-library-only code tool that
scans text/code files for TODO/FIXME/XXX/HACK markers, plus a
self-test that proves it on synthetic fixtures without network.

Rules implemented in todo_scan.py:
- Scanned extensions: .py .md .txt .js .ts .sh, recursive, sorted
- Tokens: TODO, FIXME, XXX, HACK (case-sensitive substring per line)
- Output per finding: file, line number, token; totals per token
- --json prints a stable sorted JSON object {files, findings, totals}

## Run

python3 self_test.py
python3 todo_scan.py <dir>
python3 todo_scan.py --json <dir>

## This step (written first)

- New tool folder: GOAL.md, README.md, todo_scan.py, self_test.py.
- self_test.py: standalone, no arguments, no network. Builds fixtures
  in temp dirs inside this folder, imports the tool's own code, prints
  PASS/FAIL per check, exits 0 only when every check passes.
- Status: UNTESTED - I ran nothing locally. SELFTEST_OUTPUT.md is
  written only by the HivemindOS host run; do not claim passing until
  it shows a passing run. No publish, post or upload. No other folders touched.
