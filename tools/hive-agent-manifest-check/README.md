# hive-agent-manifest-check

opportunity: none

A small stdlib-only Python checker for a JSON manifest. It requires five keys:
`name`, `version`, `entrypoint`, `license`, `untested`.

## Use

~~~
python manifest_check.py path/to/manifest.json
~~~

It prints JSON, for example:

~~~
{"ok": false, "problems": ["missing required key: license"]}
~~~

Exit code: 0 ok, 1 problems found, 2 wrong usage.

Problems reported:
- a required key is absent (`missing required key: X`)
- a required key is null or a blank string (`empty value for key: X`)
- the file is missing, unreadable, or not valid JSON
- the top level is not a JSON object

`untested: false` is a valid value; it is not treated as empty.

In Python: `manifest_check.check_manifest(dict)` or `manifest_check.check_file(path)`
both return `{"ok": bool, "problems": [..]}`.

## Self-test

~~~
python self_test.py
~~~

No arguments, no network. It writes a passing and a failing fixture into a
`fixtures/` folder here, checks both through the function and the CLI, then
deletes the fixtures. HivemindOS records each run in SELFTEST_OUTPUT.md.

## Untested

- Windows paths and non-UTF-8 files beyond the basic error path.
- Very large files.
- Value types are not validated (for example `version` as a number is accepted).
- Not run by the author at the time of writing; see SELFTEST_OUTPUT.md for the runner's result.
