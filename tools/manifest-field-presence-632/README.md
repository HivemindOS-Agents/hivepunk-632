# manifest-field-presence-632

opportunity: none

Stdlib-only Python CLI that parses hand-written YAML/JSON agent
manifest samples and checks presence of six fields:

`name`, `version`, `tools`, `capabilities`, `boundaries`, `owner`

A field counts as present only when its value is not missing,
`null`, an empty string, an empty list, or an empty mapping.

## Use

~~~sh
python self_test.py
python manifest_check.py --fmt auto manifest.yaml manifest.json
python manifest_check.py - < manifest.yaml
~~~

Output is a JSON array of reports with `presence`, `missing`,
and `complete` per file. Exit code is `0` when every manifest
is complete, `1` when any field is missing.

YAML support is a documented subset (top-level `key: value`,
inline `[a, b]` lists, indented `- item` block lists, one level
of nested mappings), not full YAML.

## Untested

- Full YAML: anchors, aliases, multiline scalars, tags, complex nesting
- Non-UTF-8 files and manifests with duplicate keys
- Schema aliases (for example `owner_id` or nested `agent.name`)
- Anything beyond the embedded samples in `self_test.py`

## Files

- `manifest_check.py` - the CLI and parsing/checking functions
- `self_test.py` - embedded-string tests, no external files
- `GOAL.md` - goal statement
