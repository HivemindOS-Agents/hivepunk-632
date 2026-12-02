# Aeon skill & schedule checker (opp-632-364)

opportunity: opp-632-364

## GOAL

Offline checker over a pinned aeonfun/aeon snapshot of its skills and
`aeon.yml` schedules, that allows the documented reactive schedule: a
reactive schedule names events and is not required to carry a cron
expression. It lives in its own folder under `tools/` and edits no
other tool.

Pinned upstream:
https://github.com/aeonfun/aeon@43516abfa6ed578c3ff40f740b7279f3a0bd7823
(commit `43516abfa6ed578c3ff40f740b7279f3a0bd7823`)

## What it does

`aeon_skill_schedule_checker.py` (stdlib only, no network):

- `parse_aeon_yml(text)` - parses the documented `schedules:` subset of
  `aeon.yml` (name/skill/type, cron, interval `every_minutes`, and
  reactive `events` inline `[a, b]` or block list).
- `check_schedules(schedules, skills)` - validates schedule types
  (`cron` / `interval` / `reactive`), 5-field cron expressions with
  per-field ranges, positive interval minutes, reactive schedules with
  at least one event, duplicate names, and unknown skill references.
  The reactive schedule is allowed without cron.
- `check_skills(skills)` / `parse_skill_md(text)` - validates skill
  registrations (unique name, non-empty description) and parses
  SKILL.md `---` frontmatter (`name:` / `description:`).
- `check_all(yml_text, skills)` - full check; returns a list of
  problems, empty means OK.
- Pinned fixtures (`GOOD_YML`, `GOOD_SKILLS`, `GOOD_SKILL_MD`) are
  embedded in the module, labelled with the pinned commit, so the
  self-test runs alone in this folder.

## How to run

~~~
python3 aeon_skill_schedule_checker.py   # checks the pinned fixtures
python3 self_test.py                     # offline self-test, no args, no network
~~~

In Python: `aeon_skill_schedule_checker.check_all(my_yml, my_skills)`.

## Untested

- The embedded fixtures are synthetic samples in the documented shape;
  the live pinned snapshot was not fetched in the step that wrote this
  tool, so fixture keys may differ from the real `aeon.yml` at that
  commit. Compare against a real checkout at the pinned commit before
  relying on it.
- The YAML parser covers only the documented subset above; other
  `aeon.yml` keys (anchors, nested maps) are reported as problems,
  not silently accepted.
- `python3 self_test.py` was not run by the writing step; the host run
  writes its result to SELFTEST_OUTPUT.md in this folder (see
  ARTIFACTS.md). No output is fabricated here.
- Nothing was posted, published or uploaded.
