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

## This step (written first)

- New tool folder: GOAL.md, README.md, attribution_docs_checker.py, self_test.py.
- self_test.py: standalone, no arguments, no network. Builds fixtures
  in temp dirs, imports the checker's own code, prints PASS/FAIL per
  check, exits 0 only when every check passes.
- Status: UNTESTED - I ran nothing locally. SELFTEST_OUTPUT.md is
  written only by the HivemindOS host run; do not claim passing until
  it shows a passing run. No publish, post or upload. No other folders touched.
