# Self-test of env-file-check

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-16T14:33:22Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/49820946753
- Tested commit: d2f086cba76d5d7319257c2066f2953e53563062
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL bad_key_empty {'ok': False, 'problems': ['line 1: empty key'], 'warnings': [], 'entries': {}, 'order': [], 'keys': [], 'count': 0, 'file': ''}
FAIL empty_value {'ok': True, 'problems': [], 'warnings': [], 'entries': {'A': ''}, 'order': ['A'], 'keys': ['A'], 'count': 1, 'file': ''}
FAIL whitespace_value {'ok': True, 'problems': [], 'warnings': [], 'entries': {'A': ''}, 'order': ['A'], 'keys': 
FAIL quote_stray {'ok': True, 'problems': [], 'warnings': [], 'entries': {'A': 'he"llo'}, 'order': ['A'], 'keys': ['A'], 'count': 1, 'file': ''}
Traceback (most recent call last):
  File "[redacted]", line 101, in <module>
    sys.exit(main())
             ~~^^
  File "[redacted]", line 56, in main
    r = tool.check_env("A=1\n", required=["A", "B"])
TypeError: check_text() got an unexpected keyword argument 'required'
~~~
