# Self-test of opp-632-364

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-08T14:23:27Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48080716901
- Tested commit: 9c08839cba1b23879f3d7536eefc8d87bc068940
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL t_bad_snapshot_four_problems: AssertionError(['skills/demo-skill/SKILL.md: unclosed front matter', 'skills/demo-skill/SKILL.md: missing description'])
  }
}
PASS good_snapshot_clean
PASS cron_values
PASS json_shape_stable
PASS cli_and_exits
PASS readme_goal_and_no_network
self_test: 6 check(s), 1 failed
~~~
