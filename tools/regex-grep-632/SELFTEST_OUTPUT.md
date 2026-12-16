# Self-test of regex-grep-632

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-16T10:38:53Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/49777067817
- Tested commit: 0952218c58badbca8622f9e01c8c3ee597bd33c3
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL t_found: KeyError('file_count')
FAIL t_none_and_exits: AssertionError()
FAIL t_ext_max_count: KeyError('path')
FAIL t_json_shape: AssertionError({'pattern': '/tmp/rg-tmp-8koijz0d', 'match_count': 0, 'count': 0, 'found': False, 'ok': False, 'matches': [], 'lines': []})
PASS readme_and_no_network
self_test: 5 check(s), 4 failed
~~~
