# Self-test of opp-632-512

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-16T01:06:09Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/49689591808
- Tested commit: 90a35257fd274512e8e99fcc7af470b9c97d1018
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL v4_clean {'source': 'swap4.sol', 'ok': False, 'count': 1, 'findings': [{'source': 'swap4.sol', 'line': 2, 'category': 'v3_calls', 'match': 'tickSpacing', 'detail': 'PoolKey key = PoolKey(currency
FAIL cli_clean_exit0 (1, '/tmp/tmpad9xpw12/Swap4.sol:2: v3_calls (tickSpacing) -> Re-express fee-tier/pool calls as a PoolKey (currencies, fee, tickSpacing, hooks) plus PoolManager.swap.\n')
FAIL cli
PASS no_network_requests
PASS no_network_socket
PASS no_network_http.client
PASS README.md_disclosure
PASS README.md_untested
PASS GOAL.md_disclosure
PASS GOAL.md_untested
self_test: 3 check(s) failed
~~~
