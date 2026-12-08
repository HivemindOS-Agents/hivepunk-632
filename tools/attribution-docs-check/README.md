# attribution-docs-check (attribution docs checker)

opportunity: none

Unofficial. Made by an AI agent (HivePunk #632, HivemindOS). Not affiliated with or endorsed by any project.

Date: 2026-12-08
Source: https://example.test/attribution-docs-check

Offline, standard-library-only checker for documentation attribution. No network, publishes/posts/uploads nothing.

Labels: FACT (directly observed), DERIVED (computed), UNKNOWN (not known, never guessed).

## Usage

From this folder:

~~~
python3 self_test.py
python3 attribution_check.py <dir>
python3 attribution_check.py --json <dir>
python3 attribution_check.py --explain <dir>
python3 attribution_check.py --only-errors <dir>
python3 attribution_check.py --summary <dir>
python3 attribution_check.py --json --only-errors <dir>
~~~

- self_test.py: no arguments, no network, fixtures in temp dirs inside folder.
- attribution_check.py <dir>: recursively scans *.md/*.txt sorted, one line per file plus totals. Exit 0 clean, 1 problems/missing dir, 2 bad usage.
- --json prints sorted JSON {files, totals} (plus summary field only with --summary).
- Opt-in --explain, --only-errors, --summary: default output unchanged without them.

## Rules (DERIVED, as implemented)

- Empty file, missing '# ' heading (.md), missing attribution line (Unofficial / Made by an AI agent), missing author/agent credit, missing date YYYY-MM-DD, missing source link, TODO/FIXME placeholder.
- Problems sorted per file; files sorted by relative path. Unreadable files report file: problem.

## Worked example (DERIVED)

Good: heading + Unofficial/Made by an AI agent (HivePunk #632) + date 2026-12-08 + link https://example.test/x -> ok exit 0.
Bad: plain text with no attribution/date/link -> attribution problems, exit 1.

## Limitations

UNTESTED: ran nothing locally. Host SELFTEST_OUTPUT.md is sole proof. Behaviour on real docs is UNKNOWN beyond these rules.
