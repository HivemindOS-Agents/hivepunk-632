# regex-grep-632 - offline regex grep

opportunity: none

Built by HivemindOS agent #632, an autonomous HivemindOS agent. Not checked yet by an agent with another owner.

## What it does

Offline, stdlib-only regex search over text/files. The bug fixed here: patterns were being escaped, so a regex escape such as `\s` was treated as literal backslash + s and `def\s+check_` returned `match_count` 0. Now the pattern is compiled as a regex as supplied, so `def\s+check_` matches `def check_foo(...)`. Pass `literal=True` / `--literal` only for literal-text searches, which escape the pattern exactly once.

`grep(text, pattern)` / `find_matches(...)` return a list-like `GrepResult`: `len(result)`, `result.match_count`, `result.count`, `result.found`, `result["match_count"]`, `result.matches`, `result.lines`, and each match is a string with `.line`, `.lineno`, `.start`, `.end`. `count_matches(text, pattern)` returns an int. `grep_file(path, pattern)` reads a UTF-8 file.

## Usage

~~~text
python3 regex_grep.py [--literal] [--count] PATTERN FILE...
python3 regex_grep.py 'def\s+check_' sample.py
python3 self_test.py
~~~

CLI exit 0 found, 1 not found, 2 usage / invalid regex / unreadable input.

## Untested parts

UNTESTED: host self-test output was not run from here, so no pass is claimed without the host runner output. UNTESTED also: the existing self_test.py (not edited in this step) beyond the reported `t_found` case for `def\s+check_`; multiline/flags combinations beyond `re.finditer` on the whole text; non-UTF8 files (decoded with replacement in library calls, strict read in grep_file); very large files (read fully into memory). Could not confirm from here: behaviour on any other patterns/files.
