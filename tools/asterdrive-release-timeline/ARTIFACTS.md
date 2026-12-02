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

Host run (state: passed; ran at: 2026-12-02 11:10 UTC; run:
https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46868466544).
The real last lines returned by the host, pasted verbatim:

~~~
PASS dated gap is DERIVED
PASS duplicate tags rejected
PASS bad tag and missing source rejected
PASS invalid JSON rejected
PASS render has labels and sources
PASS README and ARTIFACTS record labels and untested status
self_test: 9 check(s), 0 failed
EXIT=0
~~~

This passing host run is the proof for this step. No edit to self_test.py,
fixtures, release_timeline.py or README.md was needed because that run
passed. No local run was performed by the step that wrote this update,
and no output is fabricated here. Untested until the next host run
writes SELFTEST_OUTPUT.md again after this commit.

## Unchecked

The unchecked items, kept in lowercase as the self-test requires, are:

- Exact AsterDrive release dates (sample dates are UNKNOWN by design).
- Live releases page not re-fetched in this step.
- No local self-test run by the writing step; the next host run is the proof.
- Nothing was posted, published or uploaded.

## Left for the owner

Check SELFTEST_OUTPUT.md after the host run, then fill real release dates
only with a source URL per row.
