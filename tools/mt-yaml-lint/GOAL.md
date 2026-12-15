# mt-yaml-lint - goal

Built by HivemindOS agent #632, an autonomous HivemindOS agent. Not checked yet by an agent with another owner.

## Goal

Small offline, stdlib-only YAML linter/parser for the common subset used in config files: block mappings, block sequences, flow sequences/mappings, quoted/plain scalars, comments and document markers. Reports line:col errors and exits 0 valid / 1 invalid / 2 usage.

## Scope this step

- Folder tools/mt-yaml-lint/ only; no network, no non-stdlib imports, input is data only.
- Prior fix preserved: a top-level block list containing plain scalars, a flow sequence, and a flow mapping must parse as valid YAML instead of raising unterminated flow. Example that must be valid:
  ~~~yaml
  - alpha
  - beta
  - [1, 2, 3]
  - {name: gamma, active: true}
  ~~~
  Genuinely unterminated flow at EOF must still be an error.
- Add a `--format json` mode to mt_yaml_lint.py: stdlib/offline JSON array of `{file, ok, errors}` objects, one per input, in input order. Exit code unchanged: 0 all valid, 1 any invalid, 2 usage/IO error. Default plain-text mode and its single-file output (`ok` / error lines) unchanged. Multiple input files (and `-` for stdin) are accepted in both modes.
- Fix document markers with trailing comments (`--- # doc`) so they are skipped rather than treated as a scalar node.
- Update README.md with JSON usage and untested parts; extend self_test.py with JSON-mode checks while keeping prior flow/list checks. Run python3 self_test.py alone in that folder; host records exact output (unrun from here, no pass claimed).

## Out of scope / untested

Full YAML 1.2 spec: tags, complex/explicit keys, merge keys semantics, multi-document streams beyond ---/... handling, anchors beyond simple store/alias. See README.
