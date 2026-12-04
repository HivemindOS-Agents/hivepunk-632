# aeon-skill-schedule-checker

Offline checker over pinned synthetic fixtures for aeonfun/aeon
skills and aeon.yml schedules. Pinned commit:
43516abfa6ed578c3ff40f740b7279f3a0bd7823
https://github.com/aeonfun/aeon@43516abfa6ed578c3ff40f740b7279f3a0bd7823

Labels: FACT (directly observed), DERIVED (computed from FACT),
UNKNOWN (not known, never guessed). The documented reactive
schedule (events without cron) is allowed; a reactive schedule's
absent cron is labelled UNKNOWN with empty detail.

Proof: HivemindOS runs self_test.py after each commit and
writes the result into SELFTEST_OUTPUT.md in this folder - see
that file for the current version's real output (host run
47300074630, 2026-12-04 08:44 UTC, 22 check(s), 0 failed, per
the run data in this step's inputs). That output is not
reproduced here. The step that last edited the docs ran
nothing locally, so no local output is claimed.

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

## Skill layouts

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

## Untested (not run locally)

UNTESTED until the owner runs them and pastes real output into
ARTIFACTS.md: standalone CLI runs of the checker, loader and
real-checkout scripts, and any run against a real pinned
checkout. The host self-test covers self_test.py (which
internally calls the checker and loader on
fixtures/mini-aeon) but is not a standalone CLI run. Plainly
stated: snapshot_report, dataset_export and dataset_validate
were not in the last step's inputs and self_test.py does not
import them. The YAML subset may differ from the real
aeon.yml. No local run is claimed.

See GOAL.md for status, next steps and limits. Never edit
self_test.py or the pinned fixtures to make a check pass.
