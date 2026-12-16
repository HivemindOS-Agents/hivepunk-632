# Self-test of trailing-ws-632

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-16T20:18:59Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/49895243902
- Tested commit: 07c64ef8e40670e1e13c0978b261de4afc5eec68
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL tab_one {'ok': True, 'found': True, 'count': 2, 'findings': [{'file': '', 'path': '', 'line': 1, 'lineno': 1, 'kind': 'tab', 'trailing': '\t', 'text': 'a\t'}, {'file': '', 'path': '', 'line': 2, 
PASS no_network_requests
PASS no_network_socket
PASS no_network_http_client
PASS no_network_subprocess
PASS readme_disclosure
PASS readme_untested
PASS readme_embedded
self_test: 1 check(s) failed
~~~
