# opp-632-364 - offline snapshot validator

## Goal

Validate an aeon-style snapshot directory offline: report bad cron in aeon.yml schedules, duplicate schedule names, and unclosed front matter in skills/*/SKILL.md files.

This is a stdlib-only, offline tool. It makes no network calls, uses no external URLs, and reads only the local snapshot files given to it. Input files are treated as data only.

## Usage

~~~text
python3 opp_632_364.py [snapshot-dir]
python3 opp_check.py [snapshot-dir]
python3 opp_632_364.py --format json [snapshot-dir]
python3 opp_632_364.py --explain [snapshot-dir]
python3 opp_632_364.py --only-errors [snapshot-dir]
python3 self_test.py
~~~

Text output lists one problem per line, or `ok` when no problems are found. With `--only-errors` a clean snapshot prints nothing (the `ok` line is suppressed). With `--explain` each problem line gains an explanation; explanations are opt-in and never printed by default. JSON output is an object with `ok`, `problems`, `errors`, and `count`. Exit code is 1 when problems are found, 0 when clean, and 2 for usage errors (including unknown options).

Library functions: validate_snapshot(root), validate_aeon_yml(path), validate_skill_file(path), is_valid_cron(expr), check_text(text) (returns an empty list for a good/clean snapshot and problem strings for a bad one; accepts aeon/SKILL text, a dict, a schedule list, or a path), cron_problem(expr) (None when valid, else a bad-cron problem), explain_problem(problem), scan_dir(root), and scan_text/validate_text aliases. The modules opp_check.py, main.py, validator.py, and snapshot_check.py re-export the same API and are importable stdlib-only. Import example: import opp_check; opp_check.validate_snapshot(root); opp_check.check_text(text).

## What it checks

- aeon.yml schedules: each schedule needs a valid five-field cron expression (or a known @alias); otherwise it reports the schedule index and the bad cron value.
- aeon.yml schedules: a schedule name already seen earlier is reported at the later schedule index as a duplicate name.
- skills/*/SKILL.md: front matter opened with --- on the first line must have a closing ---; otherwise it reports unclosed front matter.

## Untested parts

UNTESTED: the exact host self-test output for this folder was not run from here, so no pass is claimed without the host runner output. UNTESTED areas include the host run of python3 self_test.py, full YAML edge cases beyond the simple schedule and front-matter parsing described above (anchors, multi-line values, and complex flow mappings), and cron expressions beyond the five-field numeric check.
