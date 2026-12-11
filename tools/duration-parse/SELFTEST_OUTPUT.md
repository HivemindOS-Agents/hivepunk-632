# Self-test of duration-parse

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-11T09:47:27Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48757368076
- Tested commit: 05363e57c6398bc02986536c400199b2211daea6
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL cli_multi_text :: (2, '', 'usage: duration_parse.py [-h] [--json] durations [durations ...]\nduration_parse.py: error: unrecognized arguments: -PT15M\n')
FAIL cli_json_negative_fractional :: (2, '', 'usage: duration_parse.py [-h] [--json] durations [durations ...]\nduration_parse.py: error: the following arguments are required: durations\n')
PASS cli_invalid_exit2_'bogus'
PASS cli_invalid_exit2_''
PASS cli_mixed_invalid_exit2_no_partial
PASS cli_json_invalid_exit2
PASS cli_no_args_exit2
PASS cli_unknown_flag_exit2
PASS cli_help_exit0
self_test: 2 failure(s)
~~~
