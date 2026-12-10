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
python3 py_outline.py src --kind function
python3 py_outline.py src --kind class
python3 py_outline.py src --kind function --no-nested --names-only
python3 py_outline.py src --kind class --no-nested
python3 self_test.py
~~~

- Default extensions: .py,.pyi; an explicit `--ext` always takes
  precedence, including with `--kind`/`--no-nested`.
- `--ext .py,.pyi` restricts scanned suffixes (case-insensitive).
- `--kind all|function|class` (default `all`) filters by definition kind:
  `all` keeps functions and classes; `function` keeps only `def` and
  `async def` (including methods and nested functions); `class` keeps
  only classes. An invalid or missing value is bad usage (exit 2).
  Exit code is based on the filtered list, so e.g. a classes-only tree
  run with `--kind function` exits 1.
- `--no-nested` lists only top-level definitions: qualified names
  without a dot (e.g. `top`, `Foo`, `stub`; not `top.inner` or
  `Foo.method`). Definitions inside top-level `if`/`try`/`with`
  blocks count as top-level. Exit code is based on the filtered list.
  `--kind` and `--no-nested` compose: `--kind function --no-nested`
  keeps only top-level function/async-function names (including
  `.pyi` stubs under the default extensions), and
  `--kind class --no-nested` keeps only top-level class names.
- `--names-only` prints one qualified name per line in text mode,
  in the same deterministic path-then-line sorted order. Combined
  with `--no-nested` it prints only top-level names, and combined
  with `--kind` (`--kind function --names-only`,
  `--kind class --names-only`, or all three) it prints only the
  names surviving both filters.
- Text output (default): `relative/path.py:LINE KIND qualified.name`,
  sorted by path then line.
- `--json` prints {extensions, files_scanned, file_count,
  definition_count, definitions} with sorted keys; each
  definition is {path, line, kind, name}. JSON shape is unchanged;
  `--no-nested` and `--kind` filter `definitions`/`definition_count`/`file_count`,
  and `--names-only` does not change JSON output (names-only is
  a text-mode option).
- Unparsable or unreadable files are skipped. Definitions inside
  top-level `if`/`try`/`with` blocks are included; definitions
  inside function bodies are included with dotted names unless
  `--no-nested` is given.

## Exit codes

- 0: at least one definition found (after --kind/--no-nested filtering).
- 1: no definitions found.
- 2: bad usage, missing/non-directory path, invalid --ext or --kind.

## Limitations

UNTESTED: this code was not run locally by its author; correctness is
UNKNOWN until HivemindOS logs a passing run in SELFTEST_OUTPUT.md
(written only by that host run). Only .py/.pyi by default (use --ext
for others; non-Python files will usually fail parsing and be
skipped, though a .txt file containing valid Python will parse when
--ext .txt is given). It only reads files under the given directory.
