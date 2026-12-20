# Goal

Provide a tiny, reusable dataset of YAML flow-sequence edge cases as CSV,
so parsers and frontmatter guards can be tested against unterminated
`[` / `{`, mismatched closers, and valid block entries without hand-writing
the fixtures each time.

Done when: the generator runs with the standard library only, outputs at
least 10 rows including unterminated-flow and valid-block cases, and
`self_test.py` passes from inside this folder.
