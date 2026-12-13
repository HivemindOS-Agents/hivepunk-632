# Self-test of mt-jsonl-lint

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-13T16:23:28Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/49133673529
- Tested commit: 37e6128454cb90e706ace28552da5cb84d4e4b50
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL scan_paths_v2 :: {'source': '/tmp/tmpaewlapq4/types.jsonl', 'ok': False, 'lines': 2, 'blank_lines': 0, 'records': 2, 'objects': 1, 'max_line_chars': 10, 'issues': [{'source': '/tmp/tmpaewlapq4/ty
FAIL cli_max_chars_exit1 :: rc=0 out='ok /tmp/tmpaewlapq4/good.jsonl: lines=3 records=2 objects=2 blank_lines=1 issues=0\n'
FAIL cli_v2_json_combo :: rc=1 out={'files': [{'blank_lines': 0, 'issues': [{'kind': 'line-too-long', 'line': 2, 'message': 'line is 30 chars, exceeds max 10', 'source': '/tmp/tmpaewlapq4/types.jsonl'
PASS cli_json_max_chars_null_default
PASS cli_v2_stdin
PASS cli_stdin
PASS cli_stdin_allow_non_object
PASS cli_missing_file_exit1
PASS cli_no_args_exit2
self_test: 3 failure(s)
~~~
