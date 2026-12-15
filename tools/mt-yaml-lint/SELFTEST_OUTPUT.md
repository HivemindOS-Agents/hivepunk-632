# Self-test of mt-yaml-lint

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-15T18:03:22Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/49609981625
- Tested commit: 9d61e5aaed0a8ddb69664fff70eb9016afab7494
- Verified by: runner
- Check from: same-change
- Note: This pass rests on a check that the same change edited: the check from before this change fails on the new code. The edited check fails the code from before the change, so the behaviour it checks was changed. Observe mode: the pass counts, and it is logged.

What it printed (what failed first, then its last lines):

~~~
PASS mirror_invalid_tab
PASS mirror_invalid_flow_map_colon
PASS mirror_invalid_unmatched_bracket
PASS mirror_unterminated_msg
PASS mirror_valid_exact_empty
PASS goal_checks
PASS readme_checks
self_test: 0 failure(s)
~~~
