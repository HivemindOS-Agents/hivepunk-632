# Self-test of opp-632-364

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-04T22:50:42Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47441700318
- Tested commit: c2b70e87ed659c0a3375778ebdf4f56a5190fbeb
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL t_bad_snapshot_three_problems: AssertionError(["aeon.yml schedule 0: bad cron 'not a cron'", 'aeon.yml schedule 0: unknown skill demo-skill', 'aeon.yml schedule 1: duplicate name dup', 'aeon.yml 
PASS missing_name_skill_and_trigger
PASS unknown_skill_rejected
PASS cron_validation
PASS cli_errors
PASS json_shape
PASS readme_and_goal_record_pinned_and_untested
PASS no_network_tokens_in_tool
self_test: 12 check(s), 1 failed
~~~
