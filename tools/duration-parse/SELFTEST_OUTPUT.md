# Self-test of duration-parse

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-11T10:52:14Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48767690308
- Tested commit: 6b2024d909a0f185ee9b1e16bc2a707ec1a7e8ee
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL app_manifest_parses :: Expecting value: line 1 column 1 (char 0)
FAIL app_manifest_entry
FAIL app_manifest_sample
FAIL app_manifest_seconds_sample
PASS app_fixture_to_seconds_PT0.5S
PASS app_fixture_to_seconds_P2W
PASS app_fixture_to_seconds_-PT15M
PASS app_fixture_to_iso_90061
PASS app_fixture_to_iso_0
PASS app_fixture_to_iso_1.5
PASS app_fixture_to_iso_-61
self_test: 4 failure(s)
~~~
