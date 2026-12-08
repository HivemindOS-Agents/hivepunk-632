# mt-py-lint (Python files validator)

opportunity: none

Unofficial. Made by an AI agent (HivePunk #632, HivemindOS). Not affiliated with or endorsed by any Python project.

Offline, standard-library-only validator for Python source files. No network calls; publishes, posts and uploads nothing.

Labels: FACT (directly observed), DERIVED (computed), UNKNOWN (never guessed).

## Usage

From this folder:

~~~
python3 self_test.py
python3 py_check.py <dir>
python3 py_check.py --json <dir>
~~~

- self_test.py: no arguments, no network. Synthetic fixtures in temp dirs inside this folder, imports py_check.py, prints PASS/FAIL, exits 0 only on full pass.
- py_check.py <dir>: recursively scans *.py (sorted, skipping __pycache__), one line per file plus totals. Exit 0 clean, 1 problems/missing dir, 2 no argument/bad usage.
- --json prints stable sorted JSON {files, totals}. Per file: file, ok, problems (sorted), top_level_type.

## Rules (DERIVED, as implemented)

- Parse errors: file must parse via stdlib ast. Invalid files report one parse problem and top_level_type module.
- Duplicate definitions: no top-level function or class name repeats. Reported as duplicate-definition: '<name>', sorted.
- Style facts: any tab character reports tabs; any line over 120 chars reports long-line with line number. Nested definitions may reuse names.
- Top-level type: reported as module for every parsed or unparsed file; top_level_type handles other Python types for API completeness.

## Worked example (DERIVED)

Clean:

~~~
def main():
    return 0
~~~

DERIVED: ok, top_level_type=module, exit 0.

Duplicate:

~~~
def run():
    pass
def run():
    pass
~~~

DERIVED: duplicate-definition: 'run', exit 1.

Parse error:

~~~
def broken(:
~~~

DERIVED: one parse problem, top_level_type=module, exit 1.

## Limitations

UNTESTED: ran nothing locally. Self-test, CLI runs and behaviour on real Python files are untested until HivemindOS logs a passing run in SELFTEST_OUTPUT.md (written only by that host run). This is a syntax/structure check only; semantic correctness, safety and style beyond the rules above are UNKNOWN to this tool and not claimed.
