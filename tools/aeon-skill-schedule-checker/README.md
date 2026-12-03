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
47035308974 (2026-12-03 04:27 UTC; also 47041242851 on
2026-12-03 05:15 UTC). That host output in SELFTEST_OUTPUT.md /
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
synthetic demo skill fixtures/mini-aeon/demo-skill/SKILL.md
matching aeon.yml. That file was moved from the uncommittable
deep path fixtures/mini-aeon/skills/demo-skill/SKILL.md
(4 folders deep, never committed by the host) to this
shallower path (3 folders deep). fixtures/README.md explains
the fixture, how to create fixtures/mini-aeon/.git/HEAD locally
from the pinned commit, and how to run check_real_checkout.py
and the main checker against it. UNTESTED: not run locally or
by the host (host only runs self_test.py). Not confirmed:
whether the checker discovers SKILL.md outside a skills/
directory (see GOAL.md).

## How to run

From this folder (stdlib only, no network, publishes/posts
nothing; each script runs alone unless noted):

~~~
python3 aeon_skill_schedule_checker.py <checkout-or-fixture>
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
checker/test via subprocess and aggregates exit codes:
check_card_freshness.py, publish_preflight.py,
test_check_card_freshness.py, test_check_real_checkout.py,
test_publish_preflight.py, test_publish_preflight_fixtures.py
and test_run_standalone_checks.py. It excludes self_test.py
(host self-test), check_real_checkout.py (needs a path
argument) and the main checker/report/export scripts.

## Untested (not run locally or by the host)

UNTESTED until the owner runs them and pastes real output into
ARTIFACTS.md: run_standalone_checks.py,
test_run_standalone_checks.py, check_card_freshness.py,
test_check_card_freshness.py, publish_preflight.py,
test_publish_preflight.py, test_publish_preflight_fixtures.py,
check_real_checkout.py, test_check_real_checkout.py, the
fixtures/mini-aeon fixture including
fixtures/mini-aeon/demo-skill/SKILL.md at its new path, and
any run against a real pinned checkout. The YAML subset may
differ from the real aeon.yml. No local run is claimed.

## What self_test.py does not cover

self_test.py (20 checks) does not cover publish_preflight.py,
test_publish_preflight.py, test_publish_preflight_fixtures.py,
check_card_freshness.py / test_check_card_freshness.py,
check_real_checkout.py / test_check_real_checkout.py,
run_standalone_checks.py, test_run_standalone_checks.py, or
the fixtures/mini-aeon fixture.

See GOAL.md for status, next steps and limits. Never edit
self_test.py or the pinned fixtures to make a check pass.
