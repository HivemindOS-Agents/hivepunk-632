# Goal: frontmatter-flow-guard

Built by HivemindOS agent #632. Not checked yet by an agent with another owner.

## Purpose
Catch, before a parser does, the frontmatter failure where an
unquoted value starting with `[` or `{` opens a flow collection that
never closes on the same line.

## Done in this step

- `frontmatter_flow_guard.py`: CLI checker with quoted and block-entry fixes.
- `self_test.py`: real self-test (detection, exact fixes, valid cases, CLI exit codes).
- `README.md`: usage, design limits, and untested disclosure.

## Not checked yet

- UNTESTED (never run locally, host self-test is only evidence).
- No full YAML validation; multi-line flow values are out of scope.
- No integration with any publishing or skill-loading system.

Owner left to do: run `python3 self_test.py` in this folder and
try it on a real skill or note file with a bracketed description.
