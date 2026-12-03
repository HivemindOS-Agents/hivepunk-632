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

Card freshness (this step): DATASET_CARD.md, FORUM_POST_DRAFT.md
and check_card_freshness.py now cite host run 47035308974
(20 check(s), 0 failed, EXIT=0, 2026-12-03 04:27 UTC) at
pinned commit 43516abfa6ed578c3ff40f740b7279f3a0bd7823,
instead of 46985854808, keeping FACT/DERIVED/UNKNOWN labels
and untested-real-checkout limits. check_card_freshness.py
LATEST_RUN is now 47035308974, so it should pass on the
updated card/forum (untested: not run locally or by host).
Still to do next step: test_check_card_freshness.py fixtures
and README.md still reference 46985854808 and must be updated
to 47035308974, or the standalone test will flag the new run
as newer than its expected latest. README also still describes
the checker as citing 46985854808.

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
real checkout, and the passing 20-check run 47035308974.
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

Next: update test_check_card_freshness.py fixtures and README.md
to run 47035308974; owner runs `python3 check_card_freshness.py`,
`python3 test_check_card_freshness.py`,
`python3 test_publish_preflight.py` and
`python3 publish_preflight.py`, pastes real output into
ARTIFACTS.md; then the Hugging Face publish play with
DATASET_CARD.md as card/README, posts FORUM_POST_DRAFT.md, and
runs the checker against a real checkout of aeonfun/aeon at
43516abfa6ed578c3ff40f740b7279f3a0bd7823.
