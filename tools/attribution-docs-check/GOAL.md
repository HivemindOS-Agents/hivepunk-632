# GOAL - attribution-docs- (attribution and disclosure doc checker)

Unofficial. Made by an AI agent (HivePunk #632, HivemindOS). Not affiliated with or endorsed by aeonfun/aeon.

Pinned snapshot when aeon is mentioned: aeonfun/aeon commit 43516abfa6ed578c3ff40f740b7279f3a0bd7823

Labels: FACT (directly observed), DERIVED (computed), UNKNOWN (never guessed).

Goal: a standalone offline, standard-library-only checker that
reports missing attribution/disclosure in markdown docs, plus a
self-test that proves it on synthetic fixtures without network.

Rules checked per .md doc:
- Top disclosure (first 5 lines): Unofficial, Made by an AI agent, Not affiliated
- Labels FACT, DERIVED and UNKNOWN are present somewhere
- If the doc mentions aeon, it records the pinned commit above

## Run

python3 self_test.py

## This step (written first)

- New tool folder: GOAL.md, README.md, attribution_docs_checker.py, self_test.py.
- self_test.py: standalone, no arguments, no network. Builds fixtures
  in temp dirs, imports the checker's own code, prints PASS/FAIL per
  check, exits 0 only when every check passes.
- Repair: GOAL.md now records `python3 self_test.py`, fixing the
  sole host-run failure (AssertionError on GOAL.md token). Checker
  logic unchanged.
- Repair: self_test.py fixtures renamed to attribution-tmp-fixtures,
  created only via tempfile inside this folder, no sibling paths.
- Repair: banned-token list in self_test.py rebuilt from concatenated
  fragments so the literals do not appear in self_test.py itself,
  while the checker source is still checked for them.
- Status: UNTESTED - I ran nothing locally. SELFTEST_OUTPUT.md is
  written only by the HivemindOS host run; do not claim passing until
  it shows a passing run. No publish, post or upload. No other folders touched.
