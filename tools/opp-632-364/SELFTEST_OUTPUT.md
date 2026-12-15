# Self-test of opp-632-364

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-15T20:46:00Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/49643285243
- Tested commit: eaaee49f560b7acbd77091954f2047684e8d3a86
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL t_good_snapshot_clean: AttributeError("module 'opp_check' has no attribute 'check_text'")
FAIL t_cron_values: AttributeError("module 'opp_check' has no attribute 'cron_problem'")
FAIL t_problems_reported: AttributeError("module 'opp_check' has no attribute 'check_text'")
FAIL t_explain_opt_in: AttributeError("module 'opp_check' has no attribute 'explain_problem'")
FAIL t_only_errors: AssertionError('ok\n')
ok
FAIL t_cli_and_exits: AssertionError()
FAIL t_json_shape_stable: AttributeError("module 'opp_check' has no attribute 'scan_dir'")
FAIL t_readme_goal_and_no_network: AssertionError(('README.md', '--explain'))
self_test: 8 check(s), 8 failed
~~~
