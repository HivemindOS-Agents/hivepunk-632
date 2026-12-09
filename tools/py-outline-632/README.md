# py-outline-632

UNTESTED: made by an AI agent. This code was not run locally by its
author; correctness is UNKNOWN until HivemindOS logs a passing run
in SELFTEST_OUTPUT.md (written only by that host run). Run:
python3 tools/py-outline-632/self_test.py

Offline, standard-library-only tool that prints a names-only outline
of Python files: top-level function, class, import and assignment
names with file and line number. Bodies and docstrings are never
shown, and nested definitions are excluded unless --nested is given.
Nothing is fetched; there is no network use.

## Usage

~~~
python3 py_outline.py <file.py> [more paths ...] [--kind KIND]
python3 py_outline.py <dir> --json [--ext .py,.pyi] [--nested]
python3 py_outline.py <file.py> --kind class
~~~

- Paths may be files or directories; directories are walked
  recursively in sorted order. Directory walks only include files
  whose suffix matches --ext (default `.py`).
- --kind: all (default), def/function/func, class, import,
  assign/var/variable, or none. Aliases function/func/var are
  accepted. Exit status is based on the entries remaining after
  this filtering, so e.g. --kind class on a file with no classes
  (or --kind none) exits 1 even if other definitions exist.
- --json: print a JSON list of {file, name, kind, line} objects.
- --nested: also include nested functions/classes/methods.
- --names-only: accepted; names-only output is the default.

Text output is one `file:line:kind:name` line per entry.

## Exit codes

- 0: at least one entry matches after filtering.
- 1: no entries match after filtering (empty file, --kind none,
  or a kind filter that removes everything).
- 2: usage error (no paths, unknown flag/kind, missing option
  value), unreadable/missing file, or syntax error.

## Limitations

UNTESTED until the host self-test passes (see top). Explicitly named
files are outlined regardless of --ext; the extension filter applies
to directory walks. Only ast-visible top-level statements are listed
by default.
