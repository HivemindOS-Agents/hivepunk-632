# code-lines-632 (Python line checker)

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
python3 line_check.py --json --explain <dir>
python3 line_check.py --json --only-errors --summary <dir>
python3 line_check.py --json --explain --only-errors --summary <dir>
~~~

- self_test.py: no arguments, no network. Creates synthetic fixtures in temp dirs inside this folder, imports line_check, runs its checks, prints PASS/FAIL per check, exits 0 only on full pass.
- line_check.py <dir>: recursively scans *.py files (sorted), prints one line per file plus a totals line. Exit 0 all clean, 1 any problems or missing directory, 2 no argument or bad usage.
- --json prints a stable sorted JSON object {files, totals}. Per file: file, ok, problems (sorted). Without --summary, no summary field appears. Without --explain, no explain field appears.
- --summary is opt-in and does not change default output. In text mode it prints a final totals line beginning `summary: ` after the totals line. In --json mode it adds a `summary` field with the same totals string. Without --summary, neither appears. Exit codes are unchanged.
- --only-errors is opt-in and does not change default output. In text mode it suppresses clean-file `ok` lines. In --json mode it filters clean files out of the files list. Totals still describe all scanned files (files, clean, files_with_problems, problems). Without --only-errors, clean files appear as before. Exit codes are unchanged.
- --explain is opt-in and does not change default output. In text mode it prints a short `explain: ...` line after each problem file line, one per problem. In --json mode it adds an `explain` field to each file entry, a list aligned with that file's problems (empty list for clean files). Without --explain, no explain lines or field appear. Exit codes are unchanged.
- --only-errors, --summary and --explain may be combined: e.g. `python3 line_check.py --json --explain --only-errors --summary <dir>` filters clean files, adds the summary field, and adds explain per remaining file; text mode suppresses clean lines, prints explain lines, and still prints the `summary:` line.

## Rules (DERIVED, as implemented)

- Empty: a file with no non-blank content reports `empty: file has no content`.
- Trailing whitespace: any line ending in space or tab reports `trailing-whitespace: line N`.
- Long line: any line longer than 100 characters reports `long-line: line N length M`.
- Todo marker: any line containing `TODO` or `FIXME` reports `todo-marker: line N`.
- Tab indent: any line starting with a tab reports `tab-indent: line N`.
- No final newline: a non-empty file not ending with a newline reports `no-final-newline: file does not end with newline`.
- Unreadable files report a `file:` problem. Problems are sorted per file; files are sorted by relative path.
- Summary (--summary only): the totals string is `files=N clean=N files_with_problems=N problems=N` covering all scanned files.
- Explain (--explain only): each explanation states in plain language why that problem kind matters, aligned by position with the matching problem string.

## Worked example (DERIVED)

Clean input:

~~~
# Example

x = 1
~~~

DERIVED result: ok, problems=0, exit 0. With --summary, an extra final `summary: files=1 clean=1 files_with_problems=0 problems=0` line in text mode, or a `summary` field in --json mode. With --only-errors, text mode prints no per-file line for this clean file and --json mode lists no files, while totals still say files=1 clean=1. With --explain, text mode adds no explain line for a clean file and --json mode adds `explain: []`.

Problem input:

~~~
x = 1   
# TODO fix this
~~~

DERIVED result: trailing-whitespace and todo-marker problems, ok=false, exit 1. With --summary, the summary totals still count this file as files_with_problems=1. With --only-errors, this file still appears. With --explain, text mode prints one `explain:` line per problem after the file line, and --json mode adds two aligned explain strings.

## Limitations

UNTESTED: I ran nothing locally. The self-test, standalone CLI runs, and behaviour against real Python files are untested until HivemindOS logs a passing run in SELFTEST_OUTPUT.md (written only by that host run). Whether code is correct at runtime is UNKNOWN to this offline tool and is not claimed; it checks only the line rules above.
