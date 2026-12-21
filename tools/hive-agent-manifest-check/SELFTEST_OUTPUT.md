# Self-test of hive-agent-manifest-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-21T06:37:55Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/50744414180
- Tested commit: 7109e45437625e96717feddf46f6afb6a7d9a60d
- Verified by: runner
- Check from: same-change

What it printed (what failed first, then its last lines):

~~~
PASS CLI passing: exit 0 and ok true
PASS CLI failing: exit 1, ok false, 3 problems
PASS blank string and null are problems
PASS untested true is accepted
PASS non-object top level is a problem
PASS invalid JSON is a problem
PASS missing file is a problem
all checks passed
~~~
