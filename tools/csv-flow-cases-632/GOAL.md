# csv-flow-cases-632 — GOAL

Purpose: stdlib-only CLI that reads one CSV file and reports rows whose
column count differs from the header row, with 1-based line numbers.

Status: initial tool committed in this folder.

- `csv_flow_cases.py` — the CLI (`main()` returns the exit code).
- `self_test.py` — self-test; run with no arguments, no network.
- `README.md` — usage, exit codes, what is untested.

Exit codes: 0 clean, 1 mismatch found, 2 usage or I/O error.

What could not be confirmed: the host self-test run had not happened
when this step was written.
