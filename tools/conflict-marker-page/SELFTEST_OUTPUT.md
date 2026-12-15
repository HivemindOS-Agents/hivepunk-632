# Self-test of conflict-marker-page

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-15T15:58:18Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/49582845783
- Tested commit: f95b805a58b5b5af371853acf0215c1e7a80457c
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL report_exact_text :: 'conflict-marker-page report\na.py: total=3 <<<<<<<=1 |||||||=0 ========1 >>>>>>>=1\nb.py: total=0 <<<<<<<=0 |||||||=0 ========0 >>>>>>>=0\nc.py: total=4 <<<<<<<=1 |||||||=1 
FAIL report_clean_ok :: 'conflict-marker-page report\nx.py: total=0 <<<<<<<=0 |||||||=0 ========0 >>>>>>>=0\nok markers=0\n'
PASS app_file_input_is_local_only
PASS app_report_download_logic
PASS app_report_uses_last_results
PASS app_per_file_table_headers
PASS goal_disclosure_and_app
PASS readme_app_usage_and_untested
PASS app_marked_sample_parity
self_test: 2 failure(s)
~~~
