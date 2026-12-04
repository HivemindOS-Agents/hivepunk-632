# aeon-skill-schedule-checker

Offline checker over pinned synthetic fixtures for aeonfun/aeon
skills and aeon.yml schedules. Pinned commit:
43516abfa6ed578c3ff40f740b7279f3a0bd7823
https://github.com/aeonfun/aeon@43516abfa6ed578c3ff40f740b7279f3a0bd7823

Labels: FACT (directly observed), DERIVED (computed from FACT),
UNKNOWN (not known, never guessed). The documented reactive
schedule (events without cron) is allowed; a reactive schedule's
absent cron is labelled UNKNOWN with empty detail.

Proof: the host self-test output in the inputs (20 check(s),
0 failed, EXIT=0, run 47297684678, 2026-12-04 08:27 UTC) covers
the previous version only. UNTESTED: the new checker and
self_test.py in this step have never been run; no local or
host run is claimed for them until the host runs the new
self_test.py and that output is committed (see GOAL.md).

Publish package: DATASET_CARD.md is the card for
https://huggingface.co/datasets/hivepunk-632-4934c76e/aeon-skill-schedule-pinned-fixtures
stating synthetic fixtures, FACT/DERIVED/UNKNOWN sources,
limits and untested real checkout. FORUM_POST_DRAFT.md is a
draft only, not posted. Nothing was published, posted or
uploaded.

## Synthetic mini-aeon fixture

fixtures/mini-aeon/ is synthetic, not a real aeonfun/aeon
checkout. It contains aeon.yml (demo-cron and demo-reactive,
both referencing demo-skill by name) and the flat synthetic
demo skill fixtures/mini-aeon/skill-demo-skill.md (name
demo-skill, letters/digits/dots/dashes only).

## Skill layouts (wired in, UNTESTED)

aeon_skill_schedule_checker.py imports
flat_layout_loader.find_skill and accepts all three layouts:

~~~
skills/<name>/SKILL.md   nested
<name>/SKILL.md          one-folder
skill-<name>.md          flat
~~~

If flat_layout_loader cannot be imported, the checker falls
back to the same three-path search implemented locally.
flat_layout_loader.py also provides read_skill, layout_of and
discover, and runs standalone against a root.

## How to run

From this folder (stdlib only, no network, publishes/posts
nothing; each script runs alone unless noted):

~~~
python3 self_test.py
python3 aeon_skill_schedule_checker.py fixtures/mini-aeon
python3 flat_layout_loader.py fixtures/mini-aeon
python3 check_real_checkout.py fixtures/mini-aeon
python3 run_standalone_checks.py
~~~

## Untested (not run locally or by the host)

UNTESTED until the owner runs them and pastes real output into
ARTIFACTS.md: the new aeon_skill_schedule_checker.py, the new
self_test.py, flat_layout_loader.py, the flat fixture, and any
run against a real pinned checkout. Plainly stated: the old
checker/self_test contents were not in this step's inputs, so
they were rebuilt to the documented behaviour; snapshot_report,
dataset_export and dataset_validate were not in the inputs and
the new self_test does not import them. The YAML subset may
differ from the real aeon.yml. No local run is claimed.

See GOAL.md for status, next steps and limits. Never edit
self_test.py or the pinned fixtures to make a check pass.
