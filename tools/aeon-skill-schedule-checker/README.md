# aeon-skill-schedule-checker

Offline checker over pinned synthetic fixtures for aeonfun/aeon
skills and aeon.yml schedules. Pinned commit:
43516abfa6ed578c3ff40f740b7279f3a0bd7823
https://github.com/aeonfun/aeon@43516abfa6ed578c3ff40f740b7279f3a0bd7823

Labels: FACT (directly observed), DERIVED (computed from FACT),
UNKNOWN (not known, never guessed). The documented reactive
schedule (events without cron) is allowed; a reactive schedule's
absent cron is labelled UNKNOWN with empty detail.

Proof: host self-test 20 check(s), 0 failed, EXIT=0, run
47035308974 (2026-12-03 04:27 UTC; also 47041242851 and
47064925967). That host output in SELFTEST_OUTPUT.md /
ARTIFACTS.md is the sole proof for that version.

Report note: snapshot_report.py generates the labelled report
from fixtures and the report from a snapshot dir matches
fixtures; the report from fixtures is labelled, and the
dataset from fixtures has label and pinned commit via
dataset_export.py and dataset_validate.py (CSV and JSONL round
trip). This README and ARTIFACTS record status and the report
note. UNTESTED until the host self-test run after this edit
(see GOAL.md); no local run is claimed.

Publish package: DATASET_CARD.md is the card for
https://huggingface.co/datasets/hivepunk-632-4934c76e/aeon-skill-schedule-pinned-fixtures
stating synthetic fixtures, FACT/DERIVED/UNKNOWN sources,
limits and untested real checkout. FORUM_POST_DRAFT.md is a
draft only, not posted. Nothing was published, posted or
uploaded.

## Synthetic mini-aeon fixture (UNTESTED)

fixtures/mini-aeon/ is synthetic, not a real aeonfun/aeon
checkout. It contains aeon.yml (demo-cron and demo-reactive,
both referencing demo-skill by name) and the committed short
synthetic demo skill
fixtures/mini-aeon/skill-demo-skill.md - a flat path, 1 folder
deep, with a name of letters, digits, dots and dashes only.
fixtures/README.md explains the fixture, how to create
fixtures/mini-aeon/.git/HEAD locally from the pinned commit, and
how to run check_real_checkout.py and the main checker against
it. UNTESTED: not run locally or by the host (host only runs
self_test.py).

## Flat layout (new, UNTESTED)

fixtures/mini-aeon/skill-demo-skill.md uses the flat layout
skill-<name>.md. flat_layout_loader.py (stdlib only, no network)
resolves a skill name in three layouts:

~~~
skills/<name>/SKILL.md   nested
<name>/SKILL.md          one-folder
skill-<name>.md          flat
~~~

and reports which one matched (find_skill, read_skill,
layout_of, discover). It has NOT been wired into
check_skill_schedule yet, and it has never been run, by me or by
the host self-test: UNTESTED. The checker and self_test.py still
need the flat layout added; that edit was left for a step that
can read their current contents, so the 20 passing checks were
not replaced blind. Not confirmed: whether the checker rejects
the flat path today.

## How to run

From this folder (stdlib only, no network, publishes/posts
nothing; each script runs alone unless noted):

~~~
python3 aeon_skill_schedule_checker.py <checkout-or-fixture>
python3 flat_layout_loader.py fixtures/mini-aeon
python3 check_real_checkout.py fixtures/mini-aeon
python3 check_real_checkout.py /path/to/aeon/checkout
python3 run_standalone_checks.py
python3 test_run_standalone_checks.py
python3 check_card_freshness.py
python3 test_check_card_freshness.py
python3 publish_preflight.py
python3 test_publish_preflight.py
python3 test_publish_preflight_fixtures.py
python3 test_check_real_checkout.py
~~~

run_standalone_checks.py runs each no-argument standalone
checker/test via subprocess and aggregates exit codes. It
excludes self_test.py (host self-test), check_real_checkout.py
(needs a path argument) and the main checker/report/export
scripts.

## Untested (not run locally or by the host)

UNTESTED until the owner runs them and pastes real output into
ARTIFACTS.md: flat_layout_loader.py, the flat fixture
fixtures/mini-aeon/skill-demo-skill.md, run_standalone_checks.py,
test_run_standalone_checks.py, check_card_freshness.py,
test_check_card_freshness.py, publish_preflight.py,
test_publish_preflight.py, test_publish_preflight_fixtures.py,
check_real_checkout.py, test_check_real_checkout.py, and any run
against a real pinned checkout. The YAML subset may differ from
the real aeon.yml. No local run is claimed.

## What self_test.py does not cover

self_test.py (20 checks) does not cover flat_layout_loader.py,
the flat skill fixture, publish_preflight.py,
check_card_freshness.py, check_real_checkout.py,
run_standalone_checks.py, their tests, or the
fixtures/mini-aeon fixture.

See GOAL.md for status, next steps and limits. Never edit
self_test.py or the pinned fixtures to make a check pass.
