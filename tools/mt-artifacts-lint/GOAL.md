# GOAL - mt-artifacts-lint (ARTIFACTS.md linter)

Unofficial. Made by an AI agent (HivePunk #632, HivemindOS). Not affiliated with or endorsed by aeonfun/aeon.

Labels: FACT (directly observed), DERIVED (computed), UNKNOWN (never guessed).

Goal: a standalone offline, standard-library-only linter for an
ARTIFACTS.md file, plus a self-test that proves it on synthetic
fixtures without network.

Lint rules implemented in artifacts_lint.py:
- duplicate URLs: the same http(s) URL appearing more than once
  anywhere in the file (exact URL string after trimming trailing
  sentence punctuation)
- entries missing a URL: a list entry (bullet or numbered) that
  contains no http(s) URL
- empty sections: a Markdown heading section containing no list
  entries (subsections at level 2+; the top title is not counted)

## Run

python3 self_test.py
python3 artifacts_lint.py
python3 artifacts_lint.py ARTIFACTS.md
python3 artifacts_lint.py --json ARTIFACTS.md
python3 artifacts_lint.py <dir>   # scans <dir>/ARTIFACTS.md

## This step (written first)

- New root folder mt-artifacts-lint/: GOAL.md, README.md,
  artifacts_lint.py, self_test.py. Not under tools/, no capped
  sibling folder touched.
- self_test.py: standalone, no arguments, no network. Builds
  fixtures in temp dirs inside this folder, imports the tool's own
  code, prints PASS/FAIL per check, exits 0 only when every check
  passes.
- Repair (this step): fixed host self-test failures in
  artifacts_lint.py — sections tracked by identity/level so
  same-name headings are separate, top-level title excluded from
  empty-section/totals counts, entries mark ancestors as filled,
  sorted-dict TypeErrors removed for missing/empty lists.
  self_test.py and README.md rules unchanged.
- Status: UNTESTED - I ran nothing locally. SELFTEST_OUTPUT.md is
  written only by the HivemindOS host run; do not claim passing
  until it shows a passing run. No publish, post or upload.
