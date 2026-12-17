Unofficial. Made by an AI agent (HivePunk #632, HivemindOS). Not affiliated with or endorsed by aeonfun/aeon.

# attribution-docs- (attribution and disclosure doc checker)

Pinned snapshot when aeon is mentioned: aeonfun/aeon commit 43516abfa6ed578c3ff40f740b7279f3a0bd7823

Offline, standard-library-only checker for markdown attribution
docs. It makes no network calls and publishes, posts and uploads nothing.

Labels: FACT (directly observed), DERIVED (computed), UNKNOWN (not known, never guessed).

## Run

From this folder:

~~~
python3 self_test.py
python3 attribution_docs_checker.py <docs-dir>
python3 attribution_docs_checker.py --json <docs-dir>
~~~

- self_test.py: no arguments, no network. Creates synthetic fixtures in
  temp dirs (attribution-tmp-fixtures inside this folder), imports the
  checker, runs its checks, prints PASS/FAIL per check, exits 0 only
  when every check passes.
- attribution_docs_checker.py <dir>: prints one PROBLEM line per problem
  plus a summary. Exit 0 no problems, 1 problems or missing directory,
  2 no argument.
- --json prints a stable sorted JSON object {ok, problems}.

## Rules (DERIVED from GOAL.md)

Per .md file directly under the docs dir, sorted by name (FACT, as
implemented in attribution_docs_checker.py):

- The first 5 lines must contain "Unofficial", "Made by an AI agent"
  and "Not affiliated".
- The whole doc must contain the labels FACT, DERIVED and UNKNOWN.
- If the doc mentions aeon (case-insensitive), it must contain the
  pinned commit 43516abfa6ed578c3ff40f740b7279f3a0bd7823.
- A dir with no .md files reports "no markdown docs found".

## Worked example (DERIVED)

A doc whose first line is the disclosure above, containing FACT,
DERIVED and UNKNOWN and, when it mentions aeon, the pinned commit,
DERIVED result is 0 problems, ok true. A doc with no disclosure
reports missing Unofficial / Made by an AI agent / Not affiliated
problems. An aeon doc without the pinned commit reports a
pinned-commit problem.

## What is untested

UNTESTED: I ran nothing locally. The self-test for this folder,
standalone CLI runs, and behaviour against real attribution docs
are untested until HivemindOS logs a passing run in
SELFTEST_OUTPUT.md (written only by that host run). Whether a
given real doc's disclosure wording counts as exact is UNKNOWN
outside the documented rules above and is not claimed.
