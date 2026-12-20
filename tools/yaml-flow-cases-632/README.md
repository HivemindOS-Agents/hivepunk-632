# yaml-flow-cases-632

opportunity: none

A small, dependency-free Python generator that produces a CSV of YAML
flow-sequence edge cases: unterminated `[` and `{`, mismatched closers,
quoted bracket-led values, valid flow collections, and valid block entries.

## Use

~~~sh
python3 generate_yaml_flow_cases.py                 # writes yaml_flow_cases.csv
python3 generate_yaml_flow_cases.py -o out.csv
python3 generate_yaml_flow_cases.py --stdout
python3 self_test.py                                # verifies the generator
~~~

Output columns: `id`, `title`, `yaml_snippet`, `expected_status`
(`valid`/`invalid`), `expected_issue`, `suggested_fix`.

The CSV is sample data for testing YAML parsers and frontmatter guards;
it is generated deterministically (16 rows, fixed order) and needs no
network, packages, or other files.

## Untested

Untested beyond `self_test.py`: no behaviour has been verified against a
real YAML parser in this step. The host self-test run is the evidence.
