# duration-parse — ISO 8601 duration parser

opportunity: none

Stdlib-only, offline Python tool. Converts ISO 8601 durations to total
seconds, as a library (`parse_duration`, `parse_components`) and as a
command-line program. No network, no third-party packages.

UNTESTED pending host self-test run. No pass is claimed here without real
run output; `python3 self_test.py` in this folder is the check to run.

## Usage
~~~
python3 duration_parse.py PT1H30M
python3 duration_parse.py P1DT2H30M PT0.5S P2W -PT15M
python3 duration_parse.py PT1H30M --json
python3 duration_parse.py PT1,5S
python3 self_test.py
~~~
Text output, one line per duration argument (`<input> <total_seconds>`):
~~~
PT1H30M 5400
P2W 1209600
-PT15M -900
~~~~
JSON output (`--json`):
~~~
{"ok": true, "results": [{"input": "PT1H30M", "seconds": 5400,
  "components": {"sign": 1, "weeks": null, "days": null, "hours": 1,
                 "minutes": 30, "seconds": null, "total_seconds": 5400}}]}
~~~

Library use:
~~~
from duration_parse import parse_duration, parse_components
parse_duration("P1DT2H")        # 93600 (int)
parse_duration("PT0.5S")        # 0.5 (float)
parse_components("-PT15M")      # {"sign": -1, ..., "minutes": -15, "total_seconds": -900}
~~~
Invalid input raises `DurationError` (a subclass of `ValueError`).

## Accepted format
- Optional leading sign: `-` or `+` applies to the whole duration.
- `P` followed by either:
  - weeks alone: `P<n>W` (e.g. `P2W` = 1209600 s). Weeks are not combined
    with days or time components.
  - an optional days part `P<n>D`, then optionally `T` and time parts
    `H`, `M`, `S` in that order (e.g. `P1DT2H30M15S`, `PT15M`, `P3D`).
- At least one component is required; `P`, `PT`, and a bare trailing `T`
  (e.g. `P1DT`) are invalid.
- Fractional values are accepted only for seconds, with `.` or `,`, e.g.
  `PT0.5S`, `PT1,5S`. Results without a fraction are integers; with one,
  floats. Fractions on weeks/days/hours/minutes are rejected.
- Components must be in order and appear at most once (`PT1M2H`, `PT1H1H`
  are invalid). Empty strings, bare numbers (`3600`), lowercase designators,
  surrounding whitespace, and date-times (`P2024-01-01`) are invalid.

## Exit codes
- `0` — every duration argument parsed successfully.
- `2` — usage error (no arguments, unknown flag) or any invalid duration.
  In text mode the error goes to stderr (`error: ...`, one per bad
  argument); in `--json` mode an `{"ok": false, "errors": [...]}` object
  is printed to stdout instead. No partial results are printed on error.

## Limits / untested
- UNTESTED pending host self-test run: `self_test.py` covers valid forms,
  fractional and comma seconds, weeks, positive/negative signs, zero,
  component breakdown, text and `--json` CLI output (including stdin-free
  multiple arguments), and a range of invalid inputs expecting exit 2 —
  but it has not been run by the author of this change.
- This is the documented subset above, not all of ISO 8601: no year/month
  durations (`P1Y`, `P1M` dates), no fractional non-second units, no
  `P0003-06-04T12:30:05` alternate format, no week+day combinations.
- Large values are held as Python ints (exact); fractional seconds use
  float arithmetic and display is rounded to 6 decimal places in text
  mode (JSON carries the float value).
- Input strings are data only; nothing in them is executed.
