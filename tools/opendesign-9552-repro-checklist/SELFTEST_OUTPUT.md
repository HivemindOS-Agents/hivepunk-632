# Self-test of opendesign-9552-repro-checklist

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-11-30T16:21:04Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46460766770
- Tested commit: 88e6fe2f6628b37130afd16d91ec6201c263701d
- Verified by: runner
- Check from: same-change
- Note: This pass rests on a check that the same change edited: the check from before this change fails on the new code. The edited check fails the code from before the change, so the behaviour it checks was changed. Observe mode: the pass counts, and it is logged.

What it printed (what failed first, then its last lines):

~~~
PASS row with no issue source (empty) rejected by tool
PASS load_rows missing file raises CsvError
PASS load_rows missing column raises CsvError
PASS tool main() on bad CSV exits 1
PASS ARTIFACTS records 19-check design and unchanged data
PASS ARTIFACTS records dataset, issue and host output note
self_test: 19 check(s), 0 failed
EXIT=0
~~~
