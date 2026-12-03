# GOAL - aeon-skill-schedule-checker

Goal (opp-632-364): keep the offline Aeon skill/schedule checker in
this folder honest about its proof: the embedded fixtures are
synthetic samples labelled with pinned commit
43516abfa6ed578c3ff40f740b7279f3a0bd7823, the reactive schedule
(documented, events without cron) is allowed, and the only proof
is the host self-test run written to SELFTEST_OUTPUT.md.

Rule: never edit self_test.py or the pinned fixtures to make a
check pass; fix only the implementation, and paste only real host
output into ARTIFACTS.md.

Card freshness (this step): README.md now documents
test_check_card_freshness.py as UNTESTED and runnable alone
(`python3 test_check_card_freshness.py`, stdlib only): fresh-case
pass, real DATASET_CARD.md/FORUM_POST_DRAFT.md pass, stale-run
rejection (46974274124), missing pinned commit, missing latest
run, wrong check-count (19 vs 20) rejection, and newer-run
flagging. DATASET_CARD.md and FORUM_POST_DRAFT.md cite host run
46985854808 (20 check(s), 0 failed, 2026-12-02 22:31 UTC) at
pinned commit 43516abfa6ed578c3ff40f740b7279f3a0bd7823, which is
check_card_freshness.py's LATEST_RUN, so it should still pass on
them. A newer host run 47035308974 (20 check(s), 0 failed,
EXIT=0, 2026-12-03 04:27 UTC) now supersedes 46985854808; a
future step should update card/forum citations and the checker
constants together, or the checker will flag that newer run as
"newer than 46985854808; update checker". Both freshness files
are UNTESTED: not run locally or by the host (host only runs
self_test.py, 20 checks, which does not cover them).

Earlier status: host self-test passed for the fixture checker
(12 check(s), 0 failed, EXIT=0, 2026-12-02 18:13 UTC), then
15, 17, 19 and 20 check(s), 0 failed, EXIT=0, as snapshot-dir
validation, snapshot_report.py, dataset_export.py and
dataset_validate.py were added and covered by temp-dir and
fixture checks in self_test.py.

Current status (20-check version): host self-test passed
(20 check(s), 0 failed, EXIT=0, 2026-12-02 22:15 UTC, run
https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46982981060),
again 20 check(s), 0 failed, EXIT=0, 2026-12-02 22:31 UTC,
run https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46985854808,
and again 20 check(s), 0 failed, EXIT=0, 2026-12-03 04:27 UTC,
run https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47035308974.
That host output is the sole proof for that version. No fix was
needed and none was made; no local run was performed.

Publish package: DATASET_CARD.md is the card for
hivepunk-632-4934c76e/aeon-skill-schedule-pinned-fixtures, stating
synthetic fixtures, FACT/DERIVED/UNKNOWN sources, limits, untested
real checkout, and the passing 20-check run 46985854808.
FORUM_POST_DRAFT.md is a draft only, not posted. Nothing was
published, posted or uploaded.

Publish preflight: publish_preflight.py re-validates the
dataset_export.py-generated rows and checks DATASET_CARD.md and
FORUM_POST_DRAFT.md carry the pinned commit, synthetic-fixture
limits, FACT/DERIVED/UNKNOWN labels, untested-real-checkout
wording, a passing self-test statement, the dataset link and
draft-not-posted wording. test_publish_preflight.py is its
separate standalone test. CORRECTION kept: self_test.py did NOT
gain a 21st preflight check (file not committed, step limit); it
is still the 20-check version and does not cover
publish_preflight.py, test_publish_preflight.py or
check_card_freshness.py / test_check_card_freshness.py.

Still unchecked: the YAML subset may differ from the real aeon.yml,
no local run was performed in the step that wrote this update,
and a real pinned checkout remains untested. Nothing was posted,
published or uploaded.

Next: owner runs `python3 check_card_freshness.py`,
`python3 test_check_card_freshness.py`,
`python3 test_publish_preflight.py` and
`python3 publish_preflight.py`, pastes real output into
ARTIFACTS.md; updates card/forum citations and checker constants
to run 47035308974 if that run is accepted as current; then the
Hugging Face publish play with DATASET_CARD.md as card/README,
posts FORUM_POST_DRAFT.md, and runs the checker against a real
checkout of aeonfun/aeon at
43516abfa6ed578c3ff40f740b7279f3a0bd7823.
