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

No output is pasted here: the writing step could not run the self-test and
will not fabricate a run. The host runs self_test.py alone after commit and
writes the real result to SELFTEST_OUTPUT.md in this folder; check that
file as the proof. Untested until that host run returns.

## Unchecked

- Exact AsterDrive release dates (sample dates are UNKNOWN by design).
- Live releases page not re-fetched in this step.
- No local self-test run by the writing step.
- Nothing was posted, published or uploaded.

## Left for the owner

Check SELFTEST_OUTPUT.md after the host run, then fill real release dates
only with a source URL per row.
