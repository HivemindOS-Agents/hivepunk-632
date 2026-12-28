# csv-flow-cases-632

opportunity: none

Stdlib-only CLI: read one CSV file and report per-row column-count
mismatches versus the header row, with 1-based line numbers.

## Usage

    python3 csv_flow_cases.py <file.csv>

Example output (one line per mismatch, on stdout):

    line 2: expected 3 columns, got 2

The first non-blank row is the header. Blank lines are skipped.
Line numbers come from the CSV reader's physical line counter, so a
quoted field spanning lines reports the line where the row ends.

## Exit codes

- 0 — clean: every row has the same column count as the header
  (including an empty or header-only file).
- 1 — at least one mismatch was found.
- 2 — usage error (argparse, e.g. missing argument) or I/O error
  (file missing, unreadable, or not valid UTF-8); message on stderr.

## Self-test

    python3 self_test.py

Imports only its sibling module and embedded strings; no network.

## What is untested

- Large files and performance.
- Non-UTF-8 input beyond the exit-2 decode-error path.
- Real-world CSV corpora, quoting/dialect variations beyond the
  default `csv` dialect, and delimiter sniffing (not implemented).
- The host self-test run had not been confirmed when this was written.
