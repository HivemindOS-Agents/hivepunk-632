# Self-test of env-file-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-16T13:57:27Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/49813464910
- Tested commit: d7d2804113c9698c6164ee266521d3d58ceb5f80
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
Traceback (most recent call last):
  File "[redacted]", line 101, in <module>
    sys.exit(main())
             ~~^^
  File "[redacted]", line 33, in main
    check("sample_ok", rep["ok"] and rep["problems"] == [] and rep["warnings"] == [], rep)
                                                               ~~^^^^^^^^^^^^
KeyError: 'warnings'
~~~
