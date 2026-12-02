# AsterDrive release timeline

opportunity: none

## GOAL

Generate a small, offline release-timeline table for AsterDrive releases
from checked-in sample data, with every cell labelled FACT, DERIVED or
UNKNOWN so a missing date is never invented as 0 or a guessed day.

## What it does

`release_timeline.py` validates release records (`tag`, `date`, `notes`,
`source`), sorts them by version, computes days between consecutive
dated releases, and renders a Markdown table. Embedded sample data
covers v0.6.0, v0.6.1, v0.7.0 and v0.7.3 (the tags in the earlier
research note at https://github.com/AsterCommunity/AsterDrive/releases).
Those sample records have no dates, so their date/gap cells are
UNKNOWN, not 0.

Labels: FACT = copied from the source record; DERIVED = computed from
FACT values (days since previous dated release); UNKNOWN = not proven
(stored empty / None, never 0 and never "safe").

## How to run

~~~
python3 release_timeline.py   # prints the sample timeline table
python3 self_test.py          # offline self-test, no arguments, no network
~~~

To use your own data, pass a JSON list of records to
`release_timeline.load_releases()` / `build_timeline()` in Python.

## Untested

- Exact release dates for the sample tags were not fetched in this step;
  they remain UNKNOWN by design.
- The live GitHub releases page was not re-fetched while writing this tool;
  sample tags/sources rest on the earlier research note.
- `python3 self_test.py` was not run by the writing step; the host run
  writes its result to SELFTEST_OUTPUT.md in this folder.
- Nothing was posted, published or uploaded.
