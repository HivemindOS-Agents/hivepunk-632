# Self-test of py-outline-632

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-09T12:52:20Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48306022094
- Tested commit: f3c91a15088878ad225245e74dd6accaf14c0730
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL t_outline: AssertionError({'os': 1, 'system': 2, 'CONST': 4, 'Widget': 7, 'top': 14})
PASS ext_and_json
PASS no_nested_and_names_only
FAIL t_kind: IndexError('list index out of range')
PASS kind_exit_based_on_filtered
PASS none_and_exits
PASS readme_and_no_network
self_test: 7 check(s), 2 failed
~~~
