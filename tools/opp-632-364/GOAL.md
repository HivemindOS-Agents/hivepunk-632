# opp-632-364 - goal

## Goal

Validate an aeon-style snapshot directory offline: report bad cron in aeon.yml schedules, duplicate schedule names, and unclosed front matter in skills/*/SKILL.md files.

Checkable goal: given a snapshot directory, the tool reports aeon.yml schedule 0 bad cron 'not a cron', aeon.yml schedule 1 duplicate name 'dup', and skills/demo-skill/SKILL.md unclosed front matter for a bad snapshot, and reports ok for a clean snapshot. The importable module opp_check.py exists and re-exports the validator.

## Scope

- Folder tools/opp-632-364/ only contents described in README.md.
- Stdlib-only, offline, no network calls and no external URLs; input files are data only.
- self_test.py and its fixtures are not modified by the docs fix.

## Untested parts

UNTESTED: host self-test output was not run from here; see README.md ## Untested parts.
