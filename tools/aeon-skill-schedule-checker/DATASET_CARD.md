# aeon-skill-schedule-pinned-fixtures

Synthetic pinned-fixture dataset exported from
tools/aeon-skill-schedule-checker, an offline checker for
Aeon skill files and aeon.yml schedules.

Pinned commit (FACT):
43516abfa6ed578c3ff40f740b7279f3a0bd7823
https://github.com/aeonfun/aeon@43516abfa6ed578c3ff40f740b7279f3a0bd7823

## What this dataset is

Labelled rows (dataset_rows.csv) describing checker results over
synthetic fixtures only. Sources are labelled:

- FACT: directly observed in a fixture file (for example a
  cron string present in aeon.yml, or a skill file present
  at a path).
- DERIVED: computed by the checker from FACT (for example
  the layout matched, or whether a schedule validates).
- UNKNOWN: not known and never guessed (for example the
  absent cron of a reactive schedule).

## Layouts covered (DERIVED)

The checker accepts all three skill layouts:

~~~
skills/<name>/SKILL.md   nested
<name>/SKILL.md          one-folder
skill-<name>.md          flat
~~~

The committed pinned fixtures are fixtures/mini-aeon/aeon.yml
and fixtures/mini-aeon/skill-demo-skill.md (flat layout, skill
name demo-skill). Nested and one-folder rows in
dataset_rows.csv come from synthetic temporary fixtures built
by self_test.py at run time; they are labelled synthetic-temp.

## Reactive schedule (FACT + label rule)

The documented reactive schedule (events without cron) is
allowed. A reactive schedule has no cron, so its cron is
labelled UNKNOWN with empty detail, never treated as a
problem. A non-reactive schedule with neither cron nor
reactive is a problem.

## Host self-test record

27 check(s), 0 failed, run 47312873413. This record is for
the checker/self_test version described in README.md and
GOAL.md. HivemindOS writes each run's own output into
SELFTEST_OUTPUT.md in the tool folder; output is not
reproduced in this card.

## Limits

- Fixtures are synthetic and hand-written; they are not a
  real aeonfun/aeon checkout.
- No run against a real pinned checkout is claimed.
- The YAML subset parsed by the checker may differ from a
  real aeon.yml.
- Standalone CLI runs remain UNTESTED until the owner runs
  them (see README.md).

This dataset contains only checker fixtures and results. No
coin or token promotion is included.
