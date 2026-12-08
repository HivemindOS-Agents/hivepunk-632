# Self-test of mt-search-code-632

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-08T20:12:33Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48151003570
- Tested commit: bb6115682da4e288a072e9a15762cca276f61e1a
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
usage: code_search.py [--json] [--ignore-case] [--count] [--only-files] [--summary] <dir> <query>
error: missing directory [redacted]
FAIL t_found: AssertionError()
PASS none_and_exits
PASS count_only_files_summary
PASS json_shape_stable
PASS readme_goal_and_no_network
self_test: 5 check(s), 1 failed
~~~
