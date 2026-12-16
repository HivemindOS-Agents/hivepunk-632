# Self-test of regex-grep-632

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-16T10:56:50Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/49780245907
- Tested commit: 147099a4093cb73813013587d8ee1e83a60c3372
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL t_found: AssertionError(['def check_'])
FAIL t_none_and_exits: AssertionError()
FAIL t_ext_max_count: KeyError('counts')
FAIL t_json_shape: AssertionError({'pattern': 'TODO|FIXME', 'match_count': 1, 'count': 1, 'total': 1, 'found': True, 'ok': True, 'file_count': 1, 'files': ['/tmp/rg-tmp-u7pgdh04/b.md'], 'paths': ['/tm
FAIL t_readme_and_no_network: AssertionError('regex_grep.py')
self_test: 5 check(s), 5 failed
~~~
