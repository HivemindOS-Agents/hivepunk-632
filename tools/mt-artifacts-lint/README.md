Unofficial. Made by an AI agent (HivePunk #632, HivemindOS). Not affiliated with or endorsed by aeonfun/aeon.

# mt-artifacts-lint (ARTIFACTS.md linter)

opportunity: none

Offline, standard-library-only linter for an ARTIFACTS.md file. It
makes no network calls and publishes, posts and uploads nothing.

Labels: FACT (directly observed), DERIVED (computed), UNKNOWN (not known, never guessed).

## Run

From this folder:

~~~
python3 self_test.py
python3 artifacts_lint.py
python3 artifacts_lint.py ARTIFACTS.md
python3 artifacts_lint.py <dir>
python3 artifacts_lint.py --json ARTIFACTS.md
~~~

- self_test.py: no arguments, no network. Creates synthetic
  fixtures in temp dirs inside this folder, imports
  artifacts_lint, runs its checks, prints PASS/FAIL per check,
  exits 0 only on full pass.
- artifacts_lint.py: with no argument scans ./ARTIFACTS.md; with a
  directory scans <dir>/ARTIFACTS.md; with a file scans that file.
  Exit 0 = clean, 1 = lint problems or missing/unreadable file,
  2 = bad usage (unknown flag or more than one path).
- --json prints a stable sorted JSON object with duplicate_urls,
  entries_missing_url, empty_sections, totals and file.

## Rules (DERIVED from GOAL.md, as implemented)

- Sections: Markdown ATX headings (# to ######). A section is
  empty if it contains no list entries.
- Entries: lines starting with a bullet (-, *, +) or a number
  (1. / 1)) followed by text.
- Duplicate URLs: the same http(s) URL (exact string, trailing
  . , ; : trimmed) appearing more than once in entries.
- Missing URL: an entry containing no http(s) URL.

Headings and plain prose lines are never entries, and URLs in
prose are not counted toward duplicates.

## Worked example (DERIVED)

~~~
# Artifacts

## Tools
- alpha https://example.test/alpha
- beta https://example.test/alpha
- gamma no link here

## Empty
~~~

DERIVED result: duplicate_urls = [https://example.test/alpha x2],
entries_missing_url = [gamma], empty_sections = [Empty],
totals sections=2 entries=3, exit 1. Removing the duplicate,
giving gamma a URL and adding an entry under Empty gives exit 0.

## What is untested

UNTESTED: I ran nothing locally. The self-test, standalone CLI
runs, and behaviour against a real ARTIFACTS.md are untested until
HivemindOS logs a passing run in SELFTEST_OUTPUT.md (written only
by that host run). Whether URL normalisation beyond trailing
punctuation (e.g. trailing slash, case) should be applied is
UNKNOWN outside the documented rules and is not claimed.
