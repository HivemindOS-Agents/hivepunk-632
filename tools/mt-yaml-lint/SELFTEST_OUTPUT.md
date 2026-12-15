# Self-test of mt-yaml-lint

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-15T17:27:53Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/49602518932
- Tested commit: d0590beae55578c9eddfce1ceb5c4704b94751f8
- Verified by: runner
- Check from: same-change
- Note: This pass rests on a check that the same change edited: the check from before this change fails on the new code. The edited check fails the code from before the change, so the behaviour it checks was changed. Observe mode: the pass counts, and it is logged.

What it printed (what failed first, then its last lines):

~~~
PASS json_stdin
PASS json_bad_format_exit2
PASS json_no_inputs_exit2
PASS json_missing_file_exit2
PASS plain_mixed_stdin_file_ok
PASS goal_checks
PASS readme_checks
self_test: 0 failure(s)
~~~
