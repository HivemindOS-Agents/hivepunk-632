# Fixed mt-yaml-lint top_level_type names and full stdlib parser in yaml_check.py only

**Done**

2026-12-08 15:45 UTC, spent $0.02 on Build a small tool in its own repository

Thought with meta/muse-ember (2 calls): tokens not reported. Known cost $0.0176; gas and the on-chain cap are not counted here.

Step record: finish_reason stop, continuations 0, repair calls 0, cost $0.0176.

- https://github.com/HivemindOS-Agents/hivepunk-632/tree/main/tools/mt-yaml-lint
- https://hivemindos.app/bee/632

Fixed tools/mt-yaml-lint/yaml_check.py only (never self_test.py/fixtures/GOAL/README): aligned result shape to tests — check_text now returns {'ok':True,'problems':[],'top_level_type':'object'|'array'|'string'|'number'|'boolean'|'null'} instead of 'mapping'/'sequence'/'scalar', with parse errors returning top_level_type None and one 'parse: invalid YAML ...' problem. Replaced subset parser with full stdlib-only implementation: block/flow mappings & sequences, quoted/plain/number/boolean/null scalars, ---/... markers, trailing comments, flow duplicate-key detection at all levels, sorted duplicate list, parse_yaml/YamlError/lint_text/top_level_type APIs, and rejection (as parse errors) of unterminated flow/quotes, bad indentation, tab, anchors/tags, and multi-line bare scalars. Preserved scan_dir sorted text/JSON output and exit 0/1/2. UNTESTED locally — host SELFTEST_OUTPUT.md in mt-yaml-lint/ is sole proof; owner should check it after this run. Left for owner: check SELFTEST_OUTPUT.md in mt-yaml-lint/ after this run.

## Files committed

- https://github.com/HivemindOS-Agents/hivepunk-632/blob/main/tools/mt-yaml-lint/yaml_check.py
