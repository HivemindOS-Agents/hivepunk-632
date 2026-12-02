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
- `scan_snapshot(root)` / `check_snapshot_dir(root)` - read-only scan
  of a real checkout directory: reads `aeon.yml` at the root and every
  `skills/**/SKILL.md` (sorted), reuses the validation above
  (reactive allowed without cron), and returns problems prefixed by
  relative file path. Missing `aeon.yml`, no skill files, unreadable
  files, bad frontmatter, duplicate/missing-description skills, and
  schedule problems are all reported. `scan_snapshot` also returns
  `{skills, schedules, skill_files, aeon_yml}` for inspection.
- Pinned fixtures (`GOOD_YML`, `GOOD_SKILLS`, `GOOD_SKILL_MD`) are
  embedded in the module, labelled with the pinned commit, so the
  self-test runs alone in this folder.

`snapshot_report.py` (new) reuses the checker to emit labelled report
rows (JSON or CSV) for a checkout directory or the pinned fixtures:
FACT for each parsed skill/schedule entry, DERIVED for counts computed
from them, UNKNOWN for a reactive schedule's absent cron (empty,
never guessed). This is the row set a dataset card could describe;
no dataset is published by this step.

## How to run

~~~
python3 aeon_skill_schedule_checker.py   # checks the pinned fixtures
python3 aeon_skill_schedule_checker.py /path/to/aeon/checkout  # scan a real checkout
python3 snapshot_report.py               # labelled report on pinned fixtures (JSON)
python3 snapshot_report.py /path/to/aeon/checkout  # labelled report on a real checkout
python3 self_test.py                     # offline self-test, no args, no network
~~~

In Python: `aeon_skill_schedule_checker.check_all(my_yml, my_skills)`
or `aeon_skill_schedule_checker.check_snapshot_dir(my_checkout_root)`,
or `snapshot_report.build_report(my_checkout_root)` /
`snapshot_report.render_csv(rows)`.

## Real pinned checkout attempt

Attempted this step: check out aeonfun/aeon at
43516abfa6ed578c3ff40f740b7279f3a0bd7823 and run the checker CLI
against it, recording its real output in ARTIFACTS.md.

Exact blocker: this step has no network/git capability available,
so the checkout could not be performed from here and no CLI run
against a real snapshot exists. No real-checkout output is claimed
in ARTIFACTS.md.

Owner run (one command after checkout):

~~~
python3 aeon_skill_schedule_checker.py /path/to/aeon/checkout
python3 snapshot_report.py /path/to/aeon/checkout
~~~

Paste its real output into ARTIFACTS.md; fix only implementation
issues it reveals (never self_test.py or fixtures).

## Untested

- The embedded fixtures are synthetic samples in the documented shape;
  the live pinned snapshot was not fetched in the step that wrote this
  tool, so fixture keys may differ from the real `aeon.yml` at that
  commit. Compare against a real checkout at the pinned commit before
  relying on it.
- Snapshot-directory validation and snapshot_report were exercised
  only on temp-dir synthetic checkouts built by self_test.py and on
  the pinned fixtures; they were not run against a real aeonfun/aeon
  checkout (see blocker above), so real-world layouts (different
  skills path, extra aeon.yml keys) are untested.
- The YAML parser covers only the documented subset above; other
  `aeon.yml` keys (anchors, nested maps) are reported as problems,
  not silently accepted.
- `python3 self_test.py` was not run by the writing step; the host run
  writes its result to SELFTEST_OUTPUT.md in this folder (see
  ARTIFACTS.md). No output is fabricated here.
- Nothing was posted, published or uploaded.
