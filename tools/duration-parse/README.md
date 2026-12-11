# duration-parse — ISO 8601 duration parser and formatter

opportunity: none

Stdlib-only, offline Python tool. Converts ISO 8601 durations to total
seconds, and total seconds back to canonical ISO 8601 durations, as a
library (`parse_duration`, `parse_components`, `to_iso8601`) and as a
command-line program. No network, no third-party packages.

UNTESTED pending host self-test run. No pass is claimed here without real
run output; `python3 self_test.py` in this folder is the check to run.

## Usage
~~~
python3 duration_parse.py PT1H30M
python3 duration_parse.py P1DT2H30M PT0.5S P2W -PT15M
python3 duration_parse.py PT1H30M --json
python3 duration_parse.py --seconds 90061
python3 duration_parse.py --seconds 0 --seconds 1.5 --seconds -61
python3 duration_parse.py --seconds 3661.25 --json
python3 self_test.py
~~~
Duration-to-seconds text output, one line per duration argument
(`<input> <total_seconds>`):
~~~
PT1H30M 5400
P2W 1209600
-PT15M -900
~~~
Seconds-to-duration text output, one line per `--seconds` value
(`<input> <iso8601>`):
~~~
90061 P1DT1H1M1S
0 PT0S
1.5 PT1.5S
-90061 -P1DT1H1M1S
~~~
JSON output (`--json`): parse mode records have `input`, `seconds` and
`components`; `--seconds` mode records have `input`, `seconds` and
`iso8601`.
~~~
{"ok": true, "results": [{"input": "PT1H30M", "seconds": 5400,
  "components": {"sign": 1, "weeks": null, "days": null, "hours": 1,
                 "minutes": 30, "seconds": null, "total_seconds": 5400}}]}
{"ok": true, "results": [{"input": "90061", "seconds": 90061, "iso8601": "P1DT1H1M1S"}]}
~~~

Library use:
~~~
from duration_parse import parse_duration, parse_components, to_iso8601
parse_duration("P1DT2H")        # 93600 (int)
parse_duration("PT0.5S")        # 0.5 (float)
parse_components("-PT15M")      # {"sign": -1, ..., "minutes": -15, "total_seconds": -900}
to_iso8601(90061)               # "P1DT1H1M1S"
to_iso8601(0)                   # "PT0S"
to_iso8601(1.5)                 # "PT1.5S"
to_iso8601(-900)                # "-PT15M"
~~~
Invalid input raises `DurationError` (a subclass of `ValueError`) from
all three functions.

## Accepted format (parsing)
- Optional leading sign: `-` or `+` applies to the whole duration.
- `P` followed by either weeks alone (`P<n>W`) or an optional days part
  `P<n>D`, then optionally `T` and time parts `H`, `M`, `S` in order.
- At least one component is required; `P`, `PT`, `P1DT` are invalid.
- Fractional values only for seconds, with `.` or `,`, e.g. `PT0.5S`.
- Components in order, at most once. Empty strings, bare numbers,
  lowercase, surrounding whitespace, and date-times are invalid.

## Canonical output (to_iso8601 / --seconds)
- Zero component values are omitted; output is never weeks-based and
  never has a bare `T`: 86400 -> `P1D`, 3600 -> `PT1H`, 60 -> `PT1M`.
- Zero (including -0.0) -> `PT0S` with no sign.
- Negative values get a single `-` before `P`, e.g. -61 -> `-PT1M1S`.
- Fractional seconds are preserved as a decimal fraction on `S` with
  `.` separator and no trailing zeros, e.g. 3661.25 -> `PT1H1M1.25S`.
  Integral floats (5400.0) emit no fraction. `to_iso8601` accepts int,
  float and Decimal, rejects bool, strings, NaN and infinities.
- `--seconds N` repeats for multiple values; do not combine `--seconds`
  with duration arguments (usage error, exit 2). Values may be negative
  (`--seconds -61` or `--seconds=-61`) and may be fractional or in
  exponent form understood by Decimal; NaN/infinity are rejected.

## Exit codes
- `0` — every duration parsed, or every `--seconds` value converted.
- `2` — usage error (no arguments, both modes given, unknown flag,
  `--seconds` without a value) or any invalid duration/seconds value.
  In text mode errors go to stderr (`error: ...`); in `--json` mode an
  `{"ok": false, "errors": [...]}` object is printed to stdout. No
  partial results are printed on error.

## Limits / untested
- UNTESTED pending host self-test run: `self_test.py` covers valid,
  fractional/comma, week, signed and zero parsing, components, text and
  `--json` CLI in both modes, negative-duration arguments, invalid
  inputs expecting exit 2, `to_iso8601` canonical cases, and round-trips
  `parse_duration(to_iso8601(x)) == x` — but it has not been run by the
  author of this change.
- This is the documented subset above, not all of ISO 8601: no
  year/month durations, no fractional non-second units, no alternate
  format, no week+day combinations; `to_iso8601` never emits weeks.
- Large integers are exact; fractional seconds use Decimal(str(value))
  in `to_iso8601` and float arithmetic in parsing, with text display
  rounded to 6 decimal places (JSON carries the numeric value).
- Input strings are data only; nothing in them is executed.
