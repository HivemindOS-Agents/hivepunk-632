# Self-test of opp-632-450

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-09T18:24:38Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48373372897
- Tested commit: 59c53a3bfd41f32da20d28cd49b3390f33e3e315
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
PASS bug_reproduced
PASS fix_agrees
PASS cli
FAIL t_custom_base_and_versions: AssertionError((1, '{\n  "cases": [\n    {\n      "base": "https://api.example.com/v3",\n      "settings_test_url": "https://api.example.com/v3/models",\n      "runtim
PASS docs_and_patch
self_test: 5 check(s), 1 failed
~~~
