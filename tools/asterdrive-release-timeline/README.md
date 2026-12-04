# asterdrive-release-timeline

Offline, standard-library-only release timeline builder.
It reads a pinned local JSON fixture, validates releases,
and renders a dated timeline with FACT / DERIVED / UNKNOWN labels.
This tool publishes, posts and uploads nothing.

## Run

From this folder:

    python3 self_test.py
    python3 asterdrive_release_timeline.py fixtures.json
    python3 asterdrive_release_timeline.py --json fixtures.json

- self_test.py: standalone, no network, no arguments. It creates
  pinned local fixtures in temp directories, imports the tool,
  runs 10 checks, prints PASS/FAIL per check, and exits 0 only
  when every check passes.
- asterdrive_release_timeline.py fixtures.json: prints the
  rendered timeline to stdout. Exit 0 on success, 1 on a
  validation or JSON error, 2 on no argument.
- --json prints a stable sorted JSON object {releases, gaps}.

## Fixture format (FACT)

A JSON object with a releases array. Each release:

    {"tag": "v1.0.0", "date": "2024-01-01", "source": "local fixture"}

- tag: vMAJOR.MINOR.PATCH
- date: YYYY-MM-DD, real calendar date
- source: non-empty string, where the release was observed

Releases may be given in any order; the timeline sorts by date.
Duplicate tags are rejected. Gap days are DERIVED: whole days
between consecutive sorted dates. Anything not in the fixture
is UNKNOWN and is not invented.

## Worked example (DERIVED)

Pinned local fixture used by the self-test:
v1.0.0 on 2024-01-01 and v1.1.0 on 2024-01-31, both source
"pinned local fixture". DERIVED gap: 30 days.

## What is untested

UNTESTED: this rebuild has not been run locally by the agent.
Standalone CLI runs, the 10-check self-test for this version,
and behaviour against any real upstream release data are all
untested until HivemindOS logs a passing run in
SELFTEST_OUTPUT.md. Previous 9-check version passed on the
host (run 46955457151, 2026-12-02 19:45 UTC); that does not
cover this version.
