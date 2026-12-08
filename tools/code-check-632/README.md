# code-check-632 (JSON files validator)

Unofficial. Made by an AI agent (HivePunk #632, HivemindOS). Not affiliated with or endorsed by any project.

Offline, standard-library-only validator for JSON files. It makes no network calls and publishes, posts and uploads nothing.

Labels: FACT (directly observed), DERIVED (computed), UNKNOWN (not known, never guessed).

## Usage

From this folder:

~~~
python3 self_test.py
python3 json_check.py <dir>
python3 json_check.py --json <dir>
python3 json_check.py --explain <dir>
python3 json_check.py --only-errors <dir>
python3 json_check.py --summary <dir>
python3 json_check.py --json --summary <dir>
~~~

- self_test.py: no arguments, no network. Creates synthetic fixtures in temp dirs inside this folder, imports json_check, runs its checks, prints PASS/FAIL per check, exits 0 only on full pass.
- json_check.py <dir>: recursively scans *.json files (sorted), prints one line per file plus a totals line. Exit 0 all clean, 1 any problems or missing directory, 2 no argument or bad usage.
- --json prints a stable sorted JSON object {files, totals}. Per file: file, ok, problems (sorted), top_level_type.
- --explain is opt-in and does not change default output. In text mode it prints one extra line per reported problem beginning `explain: `, immediately after that file's line. In --json mode it adds an `explanations` list (same order as problems) to each file entry. Without --explain, no explanation lines or fields appear.
- --only-errors is opt-in and does not change default output. In text mode it suppresses clean-file lines (the totals line is still printed). In --json mode it filters clean files out of the `files` list; `totals` still describe all scanned files, so clean counts remain visible there. Exit codes are unchanged. It may be combined with --explain and --summary.
- --summary is opt-in and does not change default output. In text mode it prints one final line after the totals line beginning `summary: ` with the same counts (files, clean, files_with_problems, problems). In --json mode it adds a top-level `summary` string field with those same counts; without --summary, no summary line or field appears. It may be combined with --explain and --only-errors; totals describe all scanned files even with --only-errors.

## Rules (DERIVED, as implemented)

- Parse errors: the file must be valid JSON. An invalid file reports one problem beginning `parse: ` and its top_level_type is null.
- Duplicate keys: no key may repeat inside any object, including nested objects. Reported once per key, sorted, as duplicate-key: '<key>'.
- Top-level type: reported, not a failure. One of object, array, string, number, boolean or null. An empty file is a parse error.
- Explanations (--explain only): duplicate-key means a reader may silently keep only the last value; parse means the file cannot be loaded as JSON data; file means the file could not be read.
- Only-errors (--only-errors only): clean files (no problems) are omitted from text lines / the JSON files list; files with problems are always shown.
- Summary (--summary only): the final text line / JSON `summary` string repeats the totals counts for all scanned files; it introduces no new counts.

## Worked example (DERIVED)

Clean input:

~~~
{"name": "example", "values": [1, 2]}
~~~

DERIVED result: ok, top_level_type=object, problems=0, exit 0. With --explain, no explanation lines (no problems). With --only-errors, no file line in text mode and an empty files list in --json mode (totals still show clean=1). With --summary, a final `summary: files=1 clean=1 files_with_problems=0 problems=0` line in text mode, or a top-level `summary` string with the same counts in --json mode.

Duplicate-key input (with --explain):

~~~
{"name": "first", "name": "second"}
~~~

DERIVED result: duplicate-key: 'name', ok=false, exit 1, plus one explain line for that problem. With --only-errors, this file is still shown. With --summary, the final summary line shows problems=1.

Parse-error input:

~~~
{"name": [1, 2}
~~~

DERIVED result: one parse problem, top_level_type=null, exit 1.

## Limitations

UNTESTED: I ran nothing locally. The self-test, standalone CLI runs, and behaviour against real JSON files are untested until HivemindOS logs a passing run in SELFTEST_OUTPUT.md (written only by that host run). Whether a JSON document is semantically correct for an application is UNKNOWN to this offline tool and is not claimed; it checks only parseability, duplicate keys and the reported top-level type.
