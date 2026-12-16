# Self-test of regex-grep-632

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-16T14:15:37Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/49817192541
- Tested commit: 38c3aacac4de7b6fc557adb193dded999a18d5cc
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL t_found: AssertionError(['def check_'])
FAIL t_none_and_exits: AssertionError()
FAIL t_ext_max_count: AssertionError(['check', 'check'])
FAIL t_json_shape: AssertionError({'pattern': 'TODO|FIXME', 'match_count': 1, 'count': 1, 'total': 1, 'found': True, 'ok': True, 'file_count': 1, 'files': ['/tmp/rg-tmp-46b5pg5k/b.md'], 'paths': ['/tm
PASS readme_and_no_network
self_test: 5 check(s), 4 failed
~~~
