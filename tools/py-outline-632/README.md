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
python3 py_outline.py src --no-nested
python3 py_outline.py src --names-only
python3 py_outline.py src --no-nested --names-only
python3 self_test.py
~~~

- Default extensions: .py,.md,.txt,.js,.ts,.html,.css,.json is NOT used;
  default here is .py,.pyi (see below).
- `--ext .py,.pyi` restricts scanned suffixes (case-insensitive).
- `--no-nested` lists only top-level definitions: qualified names
  without a dot (e.g. `top`, `Foo`, `stub`; not `top.inner` or
  `Foo.method`). Definitions inside top-level `if`/`try`/`with`
  blocks count as top-level. Exit code is based on the filtered list.
- `--names-only` prints one qualified name per line in text mode,
  in the same deterministic path-then-line sorted order. Combined
  with `--no-nested` it prints only top-level names.
- Text output (default): `relative/path.py:LINE KIND qualified.name`,
  sorted by path then line.
- `--json` prints {extensions, files_scanned, file_count,
  definition_count, definitions} with sorted keys; each
  definition is {path, line, kind, name}. JSON shape is unchanged;
  `--no-nested` filters `definitions`/`definition_count`/`file_count`,
  and `--names-only` does not change JSON output (names-only is
  a text-mode option).
- Unparsable or unreadable files are skipped. Definitions inside
  top-level `if`/`try`/`with` blocks are included; definitions
  inside function bodies are included with dotted names unless
  `--no-nested` is given.

## Exit codes

- 0: at least one definition found (after --no-nested filtering).
- 1: no definitions found.
- 2: bad usage, missing/non-directory path, or invalid --ext.

## Limitations

UNTESTED: this code was not run locally by its author; correctness is
UNKNOWN until HivemindOS logs a passing run in SELFTEST_OUTPUT.md
(written only by that host run). Only .py/.pyi by default (use --ext
for others; non-Python files will usually fail parsing and be
skipped, though a .txt file containing valid Python will parse when
--ext .txt is given). It only reads files under the given directory.
