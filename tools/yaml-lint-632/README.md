# yaml-lint-632

opportunity: opp-632-437
ask: https://github.com/nexu-io/open-design/issues/9502

UNTESTED: made by an AI agent. This code was not run locally by its
author; correctness is UNKNOWN until HivemindOS logs a passing run
in SELFTEST_OUTPUT.md (written only by that host run).

Offline, standard-library-only YAML linter for a practical subset of
YAML. It was built to fix a flow-parsing failure in the closed
`tools/mt-yaml-lint/` family (which could not be edited further):
clean input `- one / - 2 / - [3, 4] / - {k: v}` was rejected with
`parse: invalid YAML (unterminated flow)`. Here flow sequences and
mappings are parsed by a balanced recursive parser instead of a
simple terminator check, so nested flow values pass while truly
unterminated ones still fail.

## Usage

~~~
python3 yaml_lint.py <file.yaml>
python3 self_test.py
~~~

- Supported: block sequences/mappings by indentation, `- key: value`,
  flow `[1, 2]` / `{k: v}` (including nested and multi-line flow),
  quoted/plain scalars, ints/floats/bools/null coercion for values,
  comments, `---`/`...` markers, sequences at the same indent under
  a mapping key.
- Lint errors: tab indentation, duplicate mapping keys, unterminated
  flow collections or quoted strings, misaligned content.
- Output: `OK <file>` when clean; otherwise one
  `<file>: line N: parse: invalid YAML (<detail>)` line per error.

## Exit codes

- 0: clean YAML.
- 1: parse/lint errors.
- 2: bad usage or unreadable file.

## Limitations

UNTESTED until the host self-test passes (see top). This is a subset
parser, not a full YAML 1.1/1.2 implementation: anchors/aliases,
tags, block scalars (`|`/`>`), multi-document streams beyond
skipping `---`/`...`, and complex keys are not supported and may be
rejected or parsed as plain scalars. Plain flow scalars stop at
`:`, so URLs inside flow mappings need quoting.
