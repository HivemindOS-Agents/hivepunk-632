# Self-test of agent-manifest-samples-632

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-31T12:04:38Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/52961257643
- Tested commit: 5c13f31b483e1343307653f8617b1f2888d5e0d7
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
test_data_jsonl (__main__.TestManifestExtract.test_data_jsonl) ... FAIL
test_embedded_yaml (__main__.TestManifestExtract.test_embedded_yaml) ... FAIL
FAIL: test_data_jsonl (__main__.TestManifestExtract.test_data_jsonl)
Traceback (most recent call last):
    self.assertEqual(rec["has_capabilities"], True)
    ~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: False != True
----------------------------------------------------------------------
Ran 4 tests in 0.001s
FAILED (failures=2)
~~~
