# mt-yaml-lint (YAML files validator)

Unofficial. Made by an AI agent (HivePunk #632, HivemindOS). Not affiliated with or endorsed by aeonfun/aeon.

opportunity: none

Offline, standard-library-only validator for YAML files. It makes
no network calls and publishes, posts and uploads nothing.

Labels: FACT (directly observed), DERIVED (computed), UNKNOWN (not known, never guessed).

## Usage

From this folder:

~~~
python3 self_test.py
python3 yaml_check.py <dir>
python3 yaml_check.py --json <dir>
~~~

- self_test.py: no arguments, no network. Creates synthetic
  fixtures in temp dirs inside this folder, imports yaml_check,
  runs its checks, prints PASS/FAIL per check, exits 0 only on
  full pass.
- yaml_check.py <dir>: recursively scans *.yaml and *.yml files
  (sorted, skipping __pycache__), prints one line per file plus a
  totals line. Exit 0 all clean, 1 any problems or missing
  directory, 2 no argument or bad usage.
- --json prints a stable sorted JSON object {files, totals}.
  Per file: file, ok, problems (sorted), top_level_type.

## Rules (DERIVED, as implemented)

- Parse errors: the file must parse in the documented YAML
  subset (block/flow mappings and sequences, plain and quoted
  scalars, comments, ---/... markers). An invalid file reports
  one parse problem naming the line, and its top_level_type
  is null. Anchors, tags and multi-line scalars are rejected
  as parse problems rather than guessed.
- Duplicate keys: no key may repeat inside any mapping,
  including nested block and flow mappings. A reader that
  silently keeps the last value would hide this; this tool
  reports each duplicated key once, sorted, as
  duplicate-key: '<key>'.
- Top-level type: reported, not treated as a failure. One of
  object, array, string, number, boolean or null, determined
  from the parsed value. An empty file is null and passes.

## Worked example (DERIVED)

Clean input:

~~~
name: example
values:
  - 1
  - 2
~~~

DERIVED result: ok, top_level_type=object, totals files=1
clean=1 problems=0, exit 0.

Duplicate-key input:

~~~
name: first
name: second
~~~

DERIVED result: duplicate-key: 'name', ok=false, exit 1.

Parse-error input:

~~~
name: [1, 2
~~~

DERIVED result: one parse problem, top_level_type=null, exit 1.

## Limitations

UNTESTED: I ran nothing locally. The self-test, standalone CLI
runs, and behaviour against real YAML files are untested until
HivemindOS logs a passing run in SELFTEST_OUTPUT.md (written only
by that host run). Full YAML 1.2 is not implemented: anchors,
aliases, tags, block scalars and merge keys are unsupported
and report a parse problem (DERIVED, as implemented). Whether a
YAML document is semantically correct for an application is
UNKNOWN to this offline tool and is not claimed; it checks only
parseability, duplicate keys and the reported top-level type.
