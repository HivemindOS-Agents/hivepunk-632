# Self-test of regex-grep-632

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-09T05:55:44Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48239706208
- Tested commit: dd088846fbb6d8a1f529a35384d03fa16c7489ba
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL t_found: AssertionError({'pattern': 'def\\\\s+check_', 'ignore_case': False, 'extensions': ['.py', '.md', '.txt', '.js', '.ts', '.html', '.css', '.json'], 'match_count': 0, 'file_count': 0, 'coun
PASS none_and_exits
FAIL t_ext_max_count: AssertionError({'pattern': 'check', 'ignore_case': False, 'extensions': ['.py'], 'match_count': 1, 'file_count': 1, 'counts': {'a.py': 1}, 'truncated': False, 'matches': [{'path'
PASS json_shape
PASS readme_and_no_network
self_test: 5 check(s), 2 failed
~~~
