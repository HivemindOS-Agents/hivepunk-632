# Self-test of py-outline-632

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-09T08:32:13Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48261703915
- Tested commit: 4cab0caf0592fad39f0eb1181784ecdce3a60e0e
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
PASS outline
PASS ext_and_json
PASS no_nested_and_names_only
FAIL t_kind: AssertionError((['--kind', 'function', '--no-nested'], 0, 'a.py:1:def top\nsub/d.pyi:1:def stub\n'))
FAIL t_kind_exit_based_on_filtered: AttributeError("'str' object has no attribute 'parent'")
PASS none_and_exits
PASS readme_and_no_network
self_test: 7 check(s), 2 failed
~~~
