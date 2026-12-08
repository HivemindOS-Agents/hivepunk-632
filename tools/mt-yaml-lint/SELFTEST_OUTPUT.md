# Self-test of mt-yaml-lint

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-08T15:46:21Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48097564720
- Tested commit: fd80d5ebb28c417490d0bf5b0956ea72819acc5f
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL t_clean_passes: AssertionError(('- one\n- 2\n- [3, 4]\n- {k: v}\n', {'ok': False, 'problems': ['parse: invalid YAML (unterminated flow)'], 'top_level_type': None}))
    "files_with_problems": 1,
    "problems": 3
  }
}
PASS cli_errors_and_exit_codes
PASS json_shape_stable
PASS readme_goal_and_no_network
self_test: 8 check(s), 1 failed
~~~
