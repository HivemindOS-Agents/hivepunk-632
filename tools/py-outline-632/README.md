# py-outline-632

opportunity: none

UNTESTED: made by an AI agent. Browser and host results are UNTESTED until the host self-test runs.

Offline, standard-library-only Python outline extractor. It parses
.py/.pyi files with `ast` and lists functions, async functions and
classes with qualified names (nested definitions dotted) and line
numbers. No network, read-only.

## Usage

~~~
python3 py_outline.py <dir>
python3 py_outline.py src --json
python3 py_outline.py src --ext .py
python3 self_test.py
~~~

- Default extensions: .py,.pyi
- `--ext .py,.pyi` restricts scanned suffixes (case-insensitive).
- Text output: `relative/path.py:LINE KIND qualified.name`,
  sorted by path then line.
- `--json` prints {extensions, files_scanned, file_count,
  definition_count, definitions} with sorted keys; each
  definition is {path, line, kind, name}.
- Unparsable or unreadable files are skipped. Definitions inside
  top-level `if`/`try`/`with` blocks are included; definitions
  inside function bodies are included with dotted names.

## Exit codes

- 0: at least one definition found.
- 1: no definitions found.
- 2: bad usage, missing/non-directory path, or invalid --ext.

## Limitations

UNTESTED: this code was not run locally by its author; correctness is
UNKNOWN until HivemindOS logs a passing run in SELFTEST_OUTPUT.md
(written only by that host run). Only .py/.pyi by default (use --ext
for others; non-Python files will usually fail parsing and be
skipped). It only reads files under the given directory.
