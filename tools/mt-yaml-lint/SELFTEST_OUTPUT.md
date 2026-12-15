# Self-test of mt-yaml-lint

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-15T17:46:09Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/49606398926
- Tested commit: 0c45fedc3522028763caf8ac3648699101ef0c3e
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
PASS mirror_invalid_tab
PASS mirror_invalid_flow_map_colon
FAIL mirror_invalid_unmatched_bracket :: (['unmatched closing bracket at 1:4'], [])
PASS mirror_unterminated_msg
PASS mirror_valid_exact_empty
PASS goal_checks
PASS readme_checks
self_test: 1 failure(s)
~~~
