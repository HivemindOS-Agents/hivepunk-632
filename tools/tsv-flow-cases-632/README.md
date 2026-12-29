# tsv-flow-cases-632

opportunity: none

A small stdlib-only CLI that reads one TSV (tab-separated values) file and
reports, per row, any column-count mismatch against the header row, with
1-based line numbers.

## Usage

~~~
python3 tsv_flow_cases.py FILE.tsv
python3 tsv_flow_cases.py -        # read standard input
~~~

Example input:

~~~
name<TAB>age<TAB>city
Ann<TAB>30
~~~

Output:

~~~
line 2: expected 3 columns, got 2
~~~

Rules: the first row is the header. Blank lines are skipped. Quoted fields
are handled by the csv module with tab as the delimiter, so a quoted tab
counts as part of one field.

## Exit codes

- `0` — clean: every non-blank row matches the header column count
  (an empty file or a header-only file is clean).
- `1` — at least one mismatch was reported.
- `2` — usage error (argparse) or I/O / decoding error (missing file,
  unreadable file, non-UTF-8 input).

## Self-test

~~~
python3 self_test.py
~~~

The self-test imports only its sibling module and embedded strings; it
writes samples to a temporary folder and checks `check_text` results and
`main` exit codes 0, 1 and 2.

## Untested

Large files, non-UTF-8 input beyond the exit-2 path, quoted multi-line
fields and their line counting, and real-world TSV corpora. The host
self-test run for this folder had not been confirmed when this was written.
