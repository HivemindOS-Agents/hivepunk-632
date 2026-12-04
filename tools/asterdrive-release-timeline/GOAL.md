# GOAL - asterdrive-release-timeline

Build an offline, standard-library-only release timeline tool in
this folder. It reads a pinned local JSON fixture (no network),
validates releases, and renders a dated timeline.

Rules:
- tag must match vMAJOR.MINOR.PATCH, e.g. v1.2.3 (FACT)
- date must be YYYY-MM-DD and a real calendar date (FACT)
- source must be a non-empty string naming where the release
  was observed (FACT)
- duplicate tags are rejected (DERIVED)
- gap in days between consecutive releases, sorted by date,
  is DERIVED from the FACT dates; never guessed
- anything not in the fixture is UNKNOWN and is not invented

Labels: FACT (directly observed), DERIVED (computed), UNKNOWN
(not known, never guessed).

## This step (updated first)

- Rebuilt asterdrive_release_timeline.py so it runs standalone
  on pinned local fixtures embedded by the self-test in temp
  dirs; no network, no external files required.
- Finished self_test.py with 10 checks on local fixtures only.
- README.md states how to run it and what is untested.
- Status: UNTESTED - I ran nothing locally. Previous version
  passed on the host (run 46955457151, 2026-12-02 19:45 UTC,
  9 checks), but that does not cover this rebuild. Do not
  claim passing until HivemindOS logs a passing run and
  writes SELFTEST_OUTPUT.md. No publish, post or upload.
