# Self-test of mt-yaml-lint

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-08T13:00:30Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48065394059
- Tested commit: 8552e6de75c75b0e19fa5f3b9654bb1921aef46d
- Verified by: runner
- Check from: same-change
- Note: This pass rests on a check that the same change edited: the check from before this change fails on the new code. The edited check also passes the code from before the change, so it may have been loosened. Observe mode: the pass counts, and it is logged.

What it printed (what failed first, then its last lines):

~~~
    "files_with_problems": 1,
    "problems": 3
  }
}
PASS cli_errors_and_exit_codes
PASS json_shape_stable
PASS readme_goal_and_no_network
self_test: 8 check(s), 0 failed
~~~
