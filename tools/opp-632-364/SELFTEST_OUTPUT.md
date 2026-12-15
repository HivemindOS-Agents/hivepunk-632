# Self-test of opp-632-364

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-15T21:05:59Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/49647212017
- Tested commit: 422361524d3c18ccc11cd71e0a43f5bd52efb46f
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL t_good_snapshot_clean: AssertionError()
FAIL t_cron_values: AssertionError()
FAIL t_problems_reported: AssertionError([])
FAIL t_explain_opt_in: AssertionError()
FAIL t_only_errors: AssertionError('ok\n')
ok
FAIL t_cli_and_exits: AssertionError()
FAIL t_json_shape_stable: AttributeError("'list' object has no attribute 'keys'")
FAIL t_readme_goal_and_no_network: AssertionError(('GOAL.md', 'python3 self_test.py'))
self_test: 8 check(s), 8 failed
~~~
