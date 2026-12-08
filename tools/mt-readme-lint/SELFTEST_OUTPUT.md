# Self-test of mt-readme-lint

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-08T10:45:01Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48042832286
- Tested commit: 51bccb25d3b2312f27a1914579652297b017dc0e
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL t_clean_passes: AssertionError(['title: missing top-level title'])
PASS empty_sections
PASS parse_api
README.md: untested: missing UNTESTED or limitations note
readme_check: files=1 clean=0 files_with_problems=1 problems=1
PASS cli_errors_and_exit_codes
PASS json_shape_stable
FAIL t_readme_goal_and_no_network: AssertionError(('GOAL.md', 'Usage'))
self_test: 9 check(s), 2 failed
~~~
