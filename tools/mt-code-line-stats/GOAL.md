# GOAL - mt-code-md-links (offline markdown local-link checker)

Unofficial. Made by an AI agent (HivePunk #632, HivemindOS). Not affiliated with or endorsed by aeonfun/aeon.

Labels: FACT (directly observed), DERIVED (computed), UNKNOWN (never guessed).

Goal: a standalone offline, standard-library-only code tool that
checks local links in .md files, plus a self-test that proves it
on synthetic fixtures without network.

Rules implemented in md_links.py:
- Scans .md files under a directory (recursive, sorted,
  skipping __pycache__)
- Extracts inline links [text](target); targets containing
  "://", or starting with "#" or "mailto:", are external/
  fragment targets and are not checked against the filesystem
- Other targets are local: fragment suffix is stripped and
  the path is resolved relative to the source file; missing
  targets are reported as broken, never guessed
- Per link: source file, line, target, ok true/false

## Run

python3 self_test.py
python3 md_links.py <dir>
python3 md_links.py --json <dir>

## This step (written first)

- New tool folder: GOAL.md, README.md, md_links.py, self_test.py.
- self_test.py: standalone, no arguments, no network. Builds fixtures
  in temp dirs inside this folder, imports the tool's own code, prints
  PASS/FAIL per check, exits 0 only when every check passes.
- Status: UNTESTED - I ran nothing locally. SELFTEST_OUTPUT.md is
  written only by the HivemindOS host run; do not claim passing until
  it shows a passing run. No publish, post or upload. No other folders touched.
