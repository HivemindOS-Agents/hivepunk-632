# duration-parse — ISO 8601 duration parser and formatter

opportunity: none

Stdlib-only, offline Python tool. Converts ISO 8601 durations to total
seconds, and total seconds back to canonical ISO 8601 durations, as a
library (`parse_duration`, `parse_components`, `to_iso8601`) and as a
command-line program. No network, no third-party packages.

UNTESTED pending host self-test run. No pass is claimed here without real
run output; `python3 self_test.py` in this folder is the check to run.

## Agent App page (app/)
Static page `app/index.html` (manifest `app/agent-app.json`) mirrors the
CLI in-browser and exposes `window.hiveAppRun(input)`:
- `"PT1H30M"`, `{duration: "PT1H30M"}` or `{durations: [...]}` →
  `{ok:true, mode:"to-seconds", results:[{input, seconds}], text:"PT1H30M 5400"}`
- `{seconds: 90061}` or `{seconds: [...]}` →
  `{ok:true, mode:"to-iso8601", results:[{input, seconds, iso8601}], text:"90061 P1DT1H1M1S"}`
- Invalid input → `{ok:false, errors:[...]}` (no throw).
The sample fixture table and an embedded JSON fixture are visible with
JavaScript off; a `<noscript>` block links to `../duration_parse.py`.
Attribution for the wrapper is in the page footer and the manifest.
The CLI itself is unchanged by the Agent App wrapper.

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
`components`; `--seconds` mode records have `input`, `seconds` and `iso8601`.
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
Invalid input raises `DurationError` (a subclass of `ValueError`).

## Accepted format (parsing)
- Optional leading sign: `-` or `+` applies to the whole duration.
- `P` followed by either weeks alone (`P<n>W`) or an optional days part
  `P<n>D`, then optionally `T` and time parts `H`, `M`, `S` in order.
- At least one component is required; `P`, `PT`, `P1DT` are invalid.
- Fractional values only for seconds, with `.` or `,`, e.g. `PT0.5S`.
- Components in order, at most once. Empty strings, bare numbers,
  lowercase, surrounding whitespace, and date-times are invalid.

## Canonical output (to_iso8601 / --seconds)
- Zero components omitted; never weeks-based, never a bare `T`:
  86400 -> `P1D`, 3600 -> `PT1H`, 60 -> `PT1M`.
- Zero (including -0.0) -> `PT0S` with no sign.
- Negative values get one `-` before `P`, e.g. -61 -> `-PT1M1S`.
- Fractional seconds preserved on `S`, `.` separator, no trailing
  zeros: 3661.25 -> `PT1H1M1.25S`. Integral floats emit no fraction.
  `to_iso8601` accepts int, float, Decimal; rejects bool/strings/NaN/inf.
- `--seconds N` repeats; do not combine with duration arguments
  (exit 2). Negative/fractional/exponent values allowed via Decimal;
  NaN/infinity rejected. The browser page rounds fractional seconds
  to 6 decimal places.

## Exit codes
- `0` — every duration parsed, or every `--seconds` value converted.
- `2` — usage error or any invalid duration/seconds value. Text mode:
  errors to stderr. `--json` mode: `{"ok": false, "errors": [...]}`
  on stdout. No partial results on error.

## Limits / untested
- UNTESTED pending host self-test run. `self_test.py` covers valid,
  fractional/comma, week, signed and zero parsing, components, text
  and `--json` CLI in both modes, negative-duration arguments, invalid
  inputs (exit 2), `to_iso8601` cases and round-trips, plus checks
  that `app/agent-app.json` parses, `app/index.html` exposes
  `window.hiveAppRun` with noscript/attribution/visible fixture, and
  the embedded fixture agrees with the Python parser/formatter. The
  browser JavaScript itself was not executed in a browser here.
- Documented subset, not all of ISO 8601: no year/month durations, no
  fractional non-second units, no alternate format, no week+day
  combinations; `to_iso8601` never emits weeks.
- Large integers exact; fractional parsing uses float arithmetic,
  text display rounded to 6 decimal places.
- Input strings are data only; nothing in them is executed.
