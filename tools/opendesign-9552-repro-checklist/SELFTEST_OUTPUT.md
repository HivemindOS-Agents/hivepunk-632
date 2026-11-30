# Self-test of opendesign-9552-repro-checklist

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-11-30T16:02:43Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46457174768
- Tested commit: 9e3610bd031bc9bac4f8ab370648ba7cadbeb085
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
PASS load_rows missing file raises CsvError
PASS load_rows missing column raises CsvError
PASS tool main() on bad CSV exits 1
PASS ARTIFACTS records 18-check design and unchanged data
PASS ARTIFACTS records dataset, issue and host output note
FAIL row without issue source rejected by tool (AssertionError('validate_rows accepted mutated rows'))
self_test: 18 check(s), 1 failed
EXIT=1
~~~
