# jsonl-window-stats — JSONL sliding-window summariser

opportunity: none

Stdlib-only, offline Python tool. Reads JSON Lines, extracts one numeric
field per line, and prints summary statistics for sliding windows
over the extracted values in file order. Windows advance by `--step`
values (default 1).

UNTESTED pending host self-test run. No pass is claimed here without real
run output; `python3 self_test.py` in this folder is the check to run.

## Usage
~~~
python3 window_stats.py DATA.jsonl
python3 window_stats.py DATA.jsonl --window 5
python3 window_stats.py DATA.jsonl --window 3 --step 2
python3 window_stats.py DATA.jsonl --field price --window 3 --skip-bad
python3 window_stats.py DATA.jsonl --field nested.value --json
python3 window_stats.py DATA.jsonl --format csv
python3 window_stats.py DATA.jsonl --field price --format csv --window 2 --step 2
cat DATA.jsonl | python3 window_stats.py -
python3 window_stats.py            # stdin (default path is -)
python3 self_test.py
~~~
Input is one JSON object per line, e.g.:
~~~
{"value": 1}
{"value": 2.5}
{"value": 3}
~~~

## Behaviour
- Field: `--field` (default `value`); dotted paths like `nested.value` work.
  Missing field, non-object line, malformed JSON, string/bool/null values,
  and non-finite numbers (NaN/Infinity) count as bad lines. Booleans are
  never numeric, even though Python treats `True` as `1`.
- Bad lines: strict by default — the first bad line prints an error naming
  its 1-based line number and exits 2 (with `--json`/`--format json`, an
  `{"ok": false, "errors": [...]}` object on stdout; with `--format csv`,
  the error goes to stderr and no CSV is emitted). With `--skip-bad`, bad
  lines are skipped and counted in the JSON `skipped` field. Blank lines
  are always ignored and never counted.
- Windows: `--window N` (default 3, must be >= 1). Emits full sliding
  windows of N values. `--step S` (default 1, must be a positive integer
  >= 1) controls the stride between window starts: starts are
  0, S, 2S, ... while a full window fits. `--step 2` therefore skips
every other start, and `--step` greater than `--window` yields sparse,
  non-overlapping (or single, if only one start fits) windows — e.g.
  values 1..6 with `--window 2 --step 4` emit windows starting at 0 and 4
  only. `--step 0` or a negative `--step` is a usage error, exit 2.
  If fewer values than N were extracted (but at least one), a single
  partial window covering all of them is emitted regardless of `--step`.
  Empty input (or all lines skipped) emits no windows, exit 0
  (in CSV mode: header only).
- Per window: `count`, `sum`, `mean`, `min`, `max`, plus `index`, `start`,
  `end` (end exclusive) in JSON output. JSON output also reports the
  effective `step`.

Text output (default), one line per window:
~~~
window 0 [0:3] count=3 sum=6.5 mean=2.166667 min=1 max=3
~~~

`--json` / `--format json` output:
~~~
{"ok": true, "field": "value", "window": 3, "step": 1, "values": 3, "skipped": 0,
 "windows": [{"index": 0, "start": 0, "end": 3, "count": 3, "sum": 6.5,
              "mean": 2.1666..., "min": 1, "max": 3}]}
~~~

CSV output (`--format csv`): one header row plus one fully-quoted row per
window, in column order
`window_index,start_value_index,count,sum,mean,min,max`:
~~~
"window_index","start_value_index","count","sum","mean","min","max"
"0","0","3","6.5","2.166667","1","3"
~~~
Empty input in CSV mode emits the header line only. Numbers use the same
6-decimal-trimmed formatting as text output.

`--format` accepts `text`, `json`, or `csv`. `--json` is retained as a
backward-compatible alias for `--format json`; combining `--json` with a
different `--format` value is a usage error (exit 2).

## Exit codes
- `0` — success (including empty input / no windows; CSV header only).
- `2` — usage error (including unknown `--format`, `--window < 1`,
  `--step < 1` (zero or negative), conflicting `--json`/`--format`, or
  `--field` empty), unreadable input file, or a bad line in strict
  (non-`--skip-bad`) mode.

## Limits / untested
- UNTESTED pending host self-test run: `self_test.py` covers empty, valid,
  custom/dotted fields, boolean and string values, malformed JSON,
  strict vs `--skip-bad`, partial windows, `--step 2`, `--step` greater
  than `--window`, invalid `--step` (0/negative, exit 2), `--json`,
  `--format text/json/csv` (including CSV valid/custom-field/empty
  header-only cases), file and stdin input, and bad arguments — but it
  has not been run by the author of this change.
- Values are held in memory; very large files are not streamed.
- Sums use plain Python arithmetic (float precision applies); integers stay
  integers until a float is involved. Text/CSV numbers are rounded to 6
  decimal places for display; JSON carries full precision.
- Input content is data only; nothing in it is executed.
