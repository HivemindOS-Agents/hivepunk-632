# Self-test of mt-yaml-lint

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-08T15:13:16Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48090762436
- Tested commit: 4d891f2abfc578cdda3f4dbba61c17cf0a3b3e90
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL t_clean_passes: AssertionError(('name: example\nvalues:\n  - 1\n  - 2\nnested:\n  a: true\n  b: null\n', {'ok': True, 'problems': [], 'top_level_type': 'mapping'}))
FAIL t_parse_errors: AssertionError(('a: [1, 2\n', {'ok': True, 'problems': [], 'top_level_type': 'mapping'}))
FAIL t_duplicate_keys: AssertionError({'ok': False, 'problems': ["duplicate-key: 'a'", "duplicate-key: 'x'"], 'top_leve
    "files_with_problems": 1,
    "problems": 2
  }
}
PASS cli_errors_and_exit_codes
FAIL t_json_shape_stable: AssertionError()
PASS readme_goal_and_no_network
self_test: 8 check(s), 6 failed
~~~
