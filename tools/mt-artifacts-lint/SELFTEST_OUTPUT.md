# Self-test of mt-artifacts-lint

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-08T09:37:14Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48031230023
- Tested commit: cf33a356f4c1272640801b32f7667816316adb71
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL t_clean_file_passes: AssertionError({'duplicate_urls': [], 'entries_missing_url': [], 'empty_sections': [{'section': 'Artifacts', 'line': 1}], 'totals': {'entries': 3, 'sections': 3, 'duplicate_u
FAIL t_dirty_file_reports_all_three: TypeError("'<' not supported between instances of 'dict' and 'dict'")
PASS trailing_punctuation_and_numbered_entries
FAIL t_same_section_name_sections_counted_separately: AssertionError({'duplicate_urls': [], 'entries_missing_url': [], 'empty_sections': [], 'totals': {'entries': 1, 'sections': 2, 'duplicate_urls': 0
PASS empty_text_and_no_headings
PASS extract_urls_and_parse_api
PASS cli_errors_and_exit_codes
FAIL t_json_shape_stable: TypeError("'<' not supported between instances of 'dict' and 'dict'")
PASS readme_goal_and_no_network
self_test: 10 check(s), 4 failed
~~~
