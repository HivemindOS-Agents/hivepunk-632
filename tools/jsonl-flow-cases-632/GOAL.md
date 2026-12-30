# GOAL: jsonl-flow-cases-632

Build a small stdlib-only CLI that validates a JSONL file line by line.

- Read one JSONL file given as a single argument.
- Check each line as valid JSON.
- Report each bad line with its 1-based line number and error message.
- Exit 0 when every line is valid JSON, 1 when any line is bad, 2 on usage or I/O error.
- Ship self_test.py that imports only the sibling module and embedded strings, and README.md with usage, exit codes and what is untested.
- Work only in this folder; do not touch parked repair folders.
