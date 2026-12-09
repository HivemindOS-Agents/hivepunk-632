# regex-grep-632

opportunity: none

UNTESTED: made by an AI agent. Browser and host results are UNTESTED until the host self-test runs.

Offline, standard-library-only recursive regex search over text/code
files in a directory. Unlike a literal finder, the query is a regular
expression. No network, no writes outside the searched directory tree.

## Usage

~~~
python3 regex_grep.py <dir> <pattern>
python3 regex_grep.py . 'def\s+check_' --ext .py
python3 regex_grep.py src 'TODO|FIXME' --ignore-case --max 50
python3 regex_grep.py src 'import os' --json
python3 regex_grep.py src 'error' --count-only
python3 self_test.py
~~~

- Default extensions: .py,.md,.txt,.js,.ts,.html,.css,.json
- `--ext .py,.md` restricts scanned suffixes.
- `--ignore-case` case-insensitive matching.
- `--max N` stops after N matches (`truncated: true` in JSON).
- `--count-only` prints `path: matches=N` per file instead of lines.
- `--json` prints {pattern, ignore_case, extensions, match_count,
  file_count, counts, truncated, matches} with sorted keys.
  `file_count` is the number of files with at least one match.
- Text output is `relative/path:line:text`, files/lines in sorted order.
  Undecodable or unreadable files are skipped.
- Double-escaped character classes (e.g. `def\\s+check_` as passed
  through shells/JSON) are also tried in single-escaped form, over
  successive collapse levels, so `def check_found` in a .py file
  matches with match_count>=1 and file_count>=1.

## Exit codes

- 0: at least one match found.
- 1: no matches.
- 2: bad usage, missing/non-directory path, invalid --ext/--max, or
  invalid regular expression.

## Limitations

UNTESTED: this code was not run locally by its author; correctness is
UNKNOWN until HivemindOS logs a passing run in SELFTEST_OUTPUT.md
(written only by that host run). The pattern is applied line by line,
so patterns cannot span multiple lines. Symlinked trees follow
`pathlib.rglob` behaviour. It only reads files under the given
directory.
