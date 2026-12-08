# Self-test of mt-skill-lint

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-08T10:10:22Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48036864140
- Tested commit: d95964b8f8583ca375897239d1cd0af5ba7d4832
- Verified by: runner
- Check from: same-change

What it printed (what failed first, then its last lines):

~~~
PASS binary_refs
PASS parse_front_matter_api
SKILL.md: binary: .dll reference; binary: .dylib reference; binary: .exe reference; binary: .so reference
skill_check: files=1 clean=0 files_with_problems=1 problems=4
PASS cli_errors_and_exit_codes
PASS json_shape_stable
PASS readme_goal_and_no_network
self_test: 8 check(s), 0 failed
~~~
