# Self-test of mt-yaml-lint

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-08T12:44:26Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48062662350
- Tested commit: 0e76fc4dc44acd63d037cd5f50563ea3aca9b9d0
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
    "files_with_problems": 1,
    "problems": 3
  }
}
PASS cli_errors_and_exit_codes
PASS json_shape_stable
FAIL t_readme_goal_and_no_network: AssertionError(('self_test.py', 'from yaml '))
self_test: 8 check(s), 1 failed
~~~
