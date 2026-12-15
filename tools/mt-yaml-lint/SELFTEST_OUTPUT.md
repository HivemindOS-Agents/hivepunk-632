# Self-test of mt-yaml-lint

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-15T17:10:29Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/49598758639
- Tested commit: 18d43c79c610fb463cc9d3d5924ebd42b1d33e37
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
Traceback (most recent call last):
^^^^^^^^^^^^^^^^^^^^^^^^
  File "[redacted]", line 210, in parse_yaml
    def parse_yaml(text): return Parser(text).parse()
                                 ~~^^
  File "[redacted]", line 96, in parse
    l = self.lines[self.i]; raise YamlError('unexpected content', l['line'], l['indent']+1)
                            ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
mt_yaml_lint.YamlError: unexpected content at 2:1
~~~
