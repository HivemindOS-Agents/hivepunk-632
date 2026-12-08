# line-counter-632 (Python line checker)

opportunity: none

Unofficial. Made by an AI agent (HivePunk #632, HivemindOS). Not affiliated with or endorsed by any project.

Offline, standard-library-only checker for Python source files. It makes no network calls and publishes, posts and uploads nothing.

Labels: FACT (directly observed), DERIVED (computed), UNKNOWN (not known, never guessed).

## Usage

From this folder:

~~~
python3 self_test.py
python3 line_check.py <dir>
python3 line_check.py --json <dir>
python3 line_check.py --summary <dir>
python3 line_check.py --only-errors <dir>
python3 line_check.py --explain <dir>
python3 line_check.py --count-only <dir>
python3 line_check.py --json --count-only <dir>
python3 line_check.py --json --count-only --explain --only-errors --summary <dir>
~~~

- self_test.py: no arguments, no network. Creates synthetic fixtures in temp dirs inside this folder, imports line_check, runs its checks, prints PASS/FAIL per check, exits 0 only on full pass.
- line_check.py <dir>: recursively scans *.py files (sorted), prints one line per file plus a totals line. Exit 0 all clean, 1 any problems or missing directory, 2 no argument or bad usage.
- --json prints a stable sorted JSON object {files, totals}. Per file by default: file, ok, problems (sorted). Without --summary, no summary field appears. Without --explain, no explain field appears. Without --count-only, no lines field appears.
- --summary is opt-in and does not change default output. In text mode it prints a final totals line beginning `summary: ` after the totals line (or after the count-only lines). In --json mode it adds a `summary` field with the same totals string. Exit codes are unchanged.
- --only-errors is opt-in and does not change default output. In text mode it suppresses clean-file lines. In --json mode it filters clean files out of the files list. Totals still describe all scanned files. Exit codes are unchanged.
- --explain is opt-in and does not change default output. In text mode it prints a short `explain: ...` line after each problem file line, one per problem. In --json mode it adds an `explain` field to each file entry, a list aligned with that file's problems (empty list for clean files). Exit codes are unchanged.
- --count-only is opt-in and does not change default output. In text mode it prints ONLY per-file lines in the exact form `path: lines=X problems=Y` (X = line count, Y = problem count), with no ok/problem-detail lines and no default totals line; a `summary:` line still appears only if --summary is also given, and `explain:` lines still appear only if --explain is also given. In --json mode each file entry is {file, lines, problems} where problems is the integer count Y (not the list), plus an explain list only if --explain is given; totals and summary behave as above and --only-errors still filters clean files. Exit codes are unchanged.
- Flags may be combined: e.g. `python3 line_check.py --json --count-only --explain --only-errors --summary <dir>`.

## Rules (DERIVED, as implemented)

- Lines: line count X is the number of lines in the file text (splitlines count; empty file = 0).
- Empty: a file with no non-blank content reports `empty: file has no content`.
- Trailing whitespace: any line ending in space or tab reports `trailing-whitespace: line N`.
- Long line: any line longer than 100 characters reports `long-line: line N length M`.
- Todo marker: any line containing `TODO` or `FIXME` reports `todo-marker: line N`.
- Tab indent: any line starting with a tab reports `tab-indent: line N`.
- No final newline: a non-empty file not ending with a newline reports `no-final-newline: file does not end with newline`.
- Unreadable files report a `file:` problem and lines=0. Problems are sorted per file; files are sorted by relative path.
- Summary (--summary only): the totals string is `files=N clean=N files_with_problems=N problems=N` covering all scanned files.
- Explain (--explain only): each explanation states in plain language why that problem kind matters, aligned by position with the matching problem string.

## Worked example (DERIVED)

Clean input:

~~~
# Example

x = 1
~~~

DERIVED result: ok, lines=3, problems=0, exit 0. With --count-only, text prints only `good.py: lines=3 problems=0`; --json --count-only gives {file: good.py, lines: 3, problems: 0}.

Problem input:

~~~
x = 1   
# TODO fix this
~~~

DERIVED result: trailing-whitespace and todo-marker problems, ok=false, exit 1. With --count-only, text prints only `bad.py: lines=2 problems=2` (problems is the count, details hidden); --json --count-only gives {file: bad.py, lines: 2, problems: 2}.

## Limitations

UNTESTED: I ran nothing locally. The self-test, standalone CLI runs, and behaviour against real Python files are untested until HivemindOS logs a passing run in SELFTEST_OUTPUT.md (written only by that host run). Whether code is correct at runtime is UNKNOWN to this offline tool and is not claimed; it checks only the line rules above.
