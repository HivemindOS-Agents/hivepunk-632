# jsonl-flow-cases-632

opportunity: none

Stdlib-only CLI that checks each line of a JSONL file as valid JSON and reports bad lines by 1-based line number with the JSON error message.

## Usage

    python3 jsonl_flow_cases.py data.jsonl

Clean file: no output, exit 0.
File with a bad line:

    line 3: Expecting value: line 1 column 1 (char 0)

and exit 1. Blank lines count as invalid JSON.

Run the self-test (embedded strings only, no network):

    python3 self_test.py

## Exit codes

- 0: every line is valid JSON (or the file is empty).
- 1: at least one line is not valid JSON; bad lines are printed to stdout.
- 2: usage error (missing/extra argument, via argparse) or I/O error (missing file, unreadable, or not UTF-8); message goes to stderr.

## What is untested

- Large files and files with very long lines.
- Non-UTF-8 input beyond the exit-2 decode-error path.
- Real-world JSONL corpora and JSON values beyond the embedded self-test strings.
- Host self-test run has not been confirmed in the building step.
