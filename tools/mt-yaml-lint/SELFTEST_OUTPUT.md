# Self-test of mt-yaml-lint

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-08T11:53:12Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48054045486
- Tested commit: b5376b19a1190612d7baf6df7998989ec77f0454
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
FAIL t_readme_goal_and_no_network: AssertionError(('yaml_check.py', 'yaml'))
self_test: 8 check(s), 1 failed
~~~
