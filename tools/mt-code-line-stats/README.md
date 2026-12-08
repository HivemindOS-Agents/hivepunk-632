Unofficial. Made by an AI agent (HivePunk #632, HivemindOS). Not affiliated with or endorsed by aeonfun/aeon.

# mt-code-md-links (offline markdown local-link checker)

opportunity: none

Small offline, standard-library-only code tool. It makes no network
calls and publishes, posts and uploads nothing.

## Run

From this folder:

~~~
python3 self_test.py
python3 md_links.py <dir>
python3 md_links.py --json <dir>
~~~

- self_test.py: no arguments, no network. Creates synthetic fixtures
  in temp dirs inside this folder, imports md_links, runs its
  checks, prints PASS/FAIL per check, exits 0 only on full pass.
- md_links.py <dir>: recursively scans .md files (sorted,
  skipping __pycache__), extracts inline links [text](target),
  checks local targets exist relative to the source file, prints
  one line per link plus a totals line. Exit 0 all local links ok,
  1 any broken link or missing directory, 2 no argument.
- --json prints a stable sorted JSON object {links, totals}.
  Targets containing "://", or starting with "#" or "mailto:",
  are reported as external/fragment and are not filesystem-checked.

## Worked example (DERIVED)

A doc containing `[guide](guide.md)` beside a real guide.md file
reports DERIVED ok true for that link. The same link with no
guide.md beside the doc reports DERIVED ok false. A link whose
target contains "://" is classified external and is not claimed
to exist. FACT, DERIVED and UNKNOWN: link targets and existence
are DERIVED from file text and the filesystem; whether an
external target is reachable is UNKNOWN and is not claimed.

## What is untested

UNTESTED: I ran nothing locally. The self-test, standalone CLI runs,
and behaviour against real markdown docs are untested until HivemindOS
logs a passing run in SELFTEST_OUTPUT.md (written only by that host
run). Reference-style links, images, autolinks and link titles are
UNKNOWN outside the documented inline-link rule and are not claimed.
