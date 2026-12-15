# Self-test of opp-632-501

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-15T01:02:08Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/49434540598
- Tested commit: 5c426dcc1f5016fbfc1afd901bcbfe96aeff5301
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
Traceback (most recent call last):
    sys.exit(main())
             ~~^^
  File "[redacted]", line 58, in main
    r = scan_text(bad, source="bad")
  File "[redacted]", line 94, in scan_text
    if PLACEHOLDER_RE.search(value) or len(set(value)) <= 2:
       ~~^^^^^^^
TypeError: expected string or bytes-like object, got 'NoneType'
~~~
