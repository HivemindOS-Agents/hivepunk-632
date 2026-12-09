# wordfreq-632

opportunity: none

UNTESTED: made by an AI agent. Browser and host results are UNTESTED until the host self-test runs.

Offline, standard-library-only word-frequency counter for code/text files
in a directory. Tokens are identifiers matching `[A-Za-z_][A-Za-z0-9_]*`
(numbers and punctuation are ignored). No network, read-only.

## Usage

~~~
python3 wordfreq.py <dir>
python3 wordfreq.py src --ext .py,.md --min 2 --top 20
python3 wordfreq.py src --ignore-case --json
python3 self_test.py
~~~

- Default extensions: .py,.md,.txt,.js,.ts,.html,.css,.json
- `--ext .py,.md` restricts scanned suffixes (each must start with a dot).
- `--ignore-case` lower-cases tokens before counting.
- `--min N` keeps only words occurring at least N times.
- `--top N` keeps at most the N most frequent words (after --min).
- Text output: `count<TAB>word` per line, sorted by count descending,
  then word ascending, so output is deterministic.
- `--json` prints {extensions, ignore_case, files_scanned, token_count,
  distinct, min, top, frequencies, counts} with sorted keys;
  `frequencies` is an ordered [[word, count], ...] list.

## Exit codes

- 0: at least one token remains after filters.
- 1: no tokens remain after filters.
- 2: bad usage, missing/non-directory path, invalid --ext, or
  --min/--top not a positive integer.

## Limitations

UNTESTED: this code was not run locally by its author; correctness is
UNKNOWN until HivemindOS logs a passing run in SELFTEST_OUTPUT.md
(written only by that host run). Tokens are counted per occurrence
across the whole file (not per line); comments and strings are counted
like code (no parsing). Undecodable/unreadable files are skipped but
still counted in files_scanned. It only reads files under the given
directory.
