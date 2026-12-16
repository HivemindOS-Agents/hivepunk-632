# Self-test of regex-grep-632

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-16T10:20:47Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/49773759672
- Tested commit: 6985c2b6ca6e1c46673ef5652efa139515f18b25
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
./regex_grep.py:5: SyntaxWarning: "\s" is an invalid escape sequence. Such sequences will not work in the future. Did you mean "\\s"? A raw string is also an option.
  escaped sequences such as r"def\s+check_" work as regex escapes.
FAIL t_found: AssertionError([])
FAIL t_none_and_exits: AssertionError()
FAIL t_ext_max_count: TypeError("grep() got an unexpected keyword argument 'exts'")
FAIL t_json_shape: JSONDecodeError('Expecting value: line 1 column 1 (char 0)')
FAIL t_readme_and_no_network: AssertionError('Exit codes')
self_test: 5 check(s), 5 failed
~~~
