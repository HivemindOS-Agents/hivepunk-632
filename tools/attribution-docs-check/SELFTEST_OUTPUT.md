# Self-test of attribution-docs-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-07T22:44:12Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47937122264
- Tested commit: 4eba549819a4ef64c527706cde023b89e8f88881
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
PASS bad_doc_reports_disclosure_and_labels
PASS aeon_doc_without_pin_reported
PASS disclosure_must_be_in_first_five_lines
PASS empty_dir_and_cli_errors
PASS json_shape
PASS readme_and_goal_record_disclosure_and_untested
FAIL t_no_network_tokens_in_tool: AssertionError('urllib')
self_test: 8 check(s), 1 failed
~~~
