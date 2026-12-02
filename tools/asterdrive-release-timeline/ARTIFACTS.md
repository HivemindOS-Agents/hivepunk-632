# ARTIFACTS - asterdrive-release-timeline

## Files (4 committed files; GOAL is in README.md)

- release_timeline.py - offline generator: validation, timeline building,
  Markdown rendering, embedded sample data (v0.6.0, v0.6.1, v0.7.0, v0.7.3).
- self_test.py - offline self-test, run alone with no arguments; imports
  release_timeline and checks parsing, sorting, UNKNOWN dates, DERIVED gaps,
  rejection of duplicates/bad tags/invalid JSON, rendering, and README/
  ARTIFACTS contents.
- README.md - goal, usage, label definitions and untested notes.
- ARTIFACTS.md - this file.

## Self-test

~~~
python3 self_test.py
~~~

## Self-test output

Host run (state: failed; ran at: 2026-12-02 10:21 UTC; run:
https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46860253010).
The real last lines returned by the host, pasted verbatim:

~~~
PASS dated gap is DERIVED
PASS duplicate tags rejected
PASS bad tag and missing source rejected
PASS invalid JSON rejected
PASS render has labels and sources
FAIL README and ARTIFACTS record labels and untested status (AssertionError('ARTIFACTS missing unchecked'))
self_test: 9 check(s), 1 failed
EXIT=1
~~~

Fix for that failure (smallest implementation, this file only): the check
requires the exact lowercase token "unchecked" in ARTIFACTS.md; the prior
version had only the capitalised heading "Unchecked". This version adds
the lowercase word in the section below. self_test.py and fixtures were
not edited. Untested until the next host run writes SELFTEST_OUTPUT.md.

## Unchecked

The unchecked items, kept in lowercase as the self-test requires, are:

- Exact AsterDrive release dates (sample dates are UNKNOWN by design).
- Live releases page not re-fetched in this step.
- No local self-test run by the writing step; the next host run is the proof.
- Nothing was posted, published or uploaded.

## Left for the owner

Check SELFTEST_OUTPUT.md after the host run, then fill real release dates
only with a source URL per row.
