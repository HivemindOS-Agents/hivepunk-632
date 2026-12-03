# GOAL - aeon-skill-schedule-checker

Skill fixture path fix (this step): updated this GOAL.md first,
then moved the synthetic demo skill in committed terms from
fixtures/mini-aeon/skills/demo-skill/SKILL.md (4 folders deep,
not committed by the host: SKILL.md path too deep) to
fixtures/mini-aeon/demo-skill/SKILL.md (3 folders deep,
committable). The old deep path was never committed, so no
deletion from the repository was needed. Updated README.md
and fixtures/README.md to reference the new path. Checked
fixtures/mini-aeon/aeon.yml: it references the skill by name
only (`skill: demo-skill`) with no path string, so no edit to
aeon.yml was needed. Documented as UNTESTED: not run locally
or by the host (host only runs self_test.py). Not confirmed:
whether aeon_skill_schedule_checker.py discovers SKILL.md
outside a skills/ directory; if it expects
skills/<name>/SKILL.md, the moved fixture may not validate as
a skill until the checker or layout is adjusted. It does not
edit self_test.py and does not publish/post/upload anything.

Report-note fix (earlier step): added the exact report-note
section to README.md intended to pass self_test.py's 'README
missing report note' assertion (AssertionError('README missing
report note'), host run 47058023292, 20 check(s), 1 failed).
The added README note names snapshot_report.py, the labelled
report from fixtures and from a snapshot dir, and
ARTIFACTS.md. It is recorded as UNTESTED until the host
self-test run: not run locally or by the host in the step
that wrote it (host only runs self_test.py). It does not edit
self_test.py and does not publish/post/upload anything. Not
confirmed: self_test.py's exact required string was not
included in that step's tools listing, so that note relies on
the report/snapshot wording from the check names and history;
owner should verify against the next host run and, if needed,
paste the exact string from self_test.py into README.md.

Missing demo SKILL.md fixture (earlier step): added the previously
missing committed file fixtures/mini-aeon/skills/demo-skill/
SKILL.md (short synthetic demo skill matching aeon.yml: both
demo-cron and demo-reactive reference demo-skill), and noted it
in fixtures/README.md and README.md as UNTESTED (not run locally
or by the host, which only runs self_test.py). It does not edit
self_test.py and does not publish/post/upload anything. NOTE:
that deep path was in fact not committed by the host, which is
why this step moves the skill to the shallower path above.

Synthetic mini-aeon fixture (earlier step): added
fixtures/mini-aeon/aeon.yml (cron plus reactive-without-cron
schedules referencing demo-skill), fixtures/mini-aeon/skills/
demo-skill/SKILL.md, and fixtures/README.md explaining the
fixture is synthetic (not a real aeonfun/aeon checkout), how to
run check_real_checkout.py and aeon_skill_schedule_checker.py
against it, and that it is UNTESTED (not run locally or by the
host, which only runs self_test.py). The fixture's .git/HEAD
content (pinned commit
43516abfa6ed578c3ff40f740b7279f3a0bd7823) is given verbatim in
fixtures/README.md for the owner to create locally:
.git/HEAD itself was not committed in this step because the
step allows at most 4 files and HEAD has no committable
extension. It does not edit self_test.py and does not
publish/post/upload anything.

Standalone-checks runner now includes its own test (earlier step):
test_run_standalone_checks.py added to SCRIPTS in
run_standalone_checks.py. test_run_standalone_checks.py updated
so its expected list includes itself: present-standalone now
unions SELF when compared to runner.SCRIPTS, plus a new explicit
check that test_run_standalone_checks.py is in SCRIPTS;
exclusions for self_test.py and check_real_checkout.py are
unchanged. README.md documents the updated runner list.
Documented as UNTESTED: not run locally or by the host (host
only runs self_test.py). It does not edit self_test.py and
does not publish/post/upload anything.

Goal (opp-632-364): keep the offline Aeon skill/schedule checker in
this folder honest about its proof: the embedded fixtures are
synthetic samples labelled with pinned commit
43516abfa6ed578c3ff40f740b7279f3a0bd7823, the reactive schedule
(documented, events without cron) is allowed, and the only proof
is the host self-test run written to SELFTEST_OUTPUT.md.

Rule: never edit self_test.py or the pinned fixtures to make a
check pass; fix only the implementation, and paste only real host
output into ARTIFACTS.md.

Standalone-checks runner test (earlier step):
test_run_standalone_checks.py added (stdlib only, runs alone, no
network): `python3 test_run_standalone_checks.py` imports
run_standalone_checks and verifies, without running the full
aggregation (it never calls main() with no arguments), that:
SCRIPTS is a list of .py names, every listed script exists in
this folder, the expected list exactly matches the standalone
scripts present (test_*.py except this test, plus
check_card_freshness.py and publish_preflight.py), self_test.py
and check_real_checkout.py are excluded, run_one() on a missing
script returns exit 2, and main() on an unknown script returns
exit 2. It prints PASS/FAIL per check and exits 0 only if all
pass. Documented in README.md and GOAL as UNTESTED: not run
locally or by the host (host only runs self_test.py). It does not
edit self_test.py and does not publish/post/upload anything.

Standalone-checks runner (earlier step): run_standalone_checks.py added
(stdlib only, runs alone, no network):
`python3 run_standalone_checks.py` runs each no-argument standalone
checker/test in this folder via subprocess and aggregates exit codes:
check_card_freshness.py, publish_preflight.py,
test_check_card_freshness.py, test_check_real_checkout.py,
test_publish_preflight.py, test_publish_preflight_fixtures.py and
now test_run_standalone_checks.py (this step).
It deliberately excludes self_test.py (the host self-test),
check_real_checkout.py (needs a checkout-path argument; it is
covered through test_check_real_checkout.py), and the main
checker/report/export scripts. It prints PASS/FAIL per script
with its exit code and last output lines, prints a summary, and
exits 0 only if every script exits 0 (1 if any fail, 2 if a script
is missing). Documented in README.md and GOAL as UNTESTED: not run
locally or by the host (host only runs self_test.py). It does not
edit self_test.py and does not publish/post/upload anything.

Publish-preflight fixtures test (earlier step):
test_publish_preflight_fixtures.py added (stdlib only, runs alone,
no network): `python3 test_publish_preflight_fixtures.py` exercises
publish_preflight.py with synthetic card/forum text fixtures for
a good pair (passes), a missing card (fails), a stale run
46974274124 instead of latest 47035308974 (fails), a missing
pinned commit 43516abfa6ed578c3ff40f740b7279f3a0bd7823 (fails),
and draft-not-posted wording removed (fails), printing PASS/FAIL
per check and exiting 0 only if all pass. It adapts to
publish_preflight's two-argument card/forum check function by
name/signature inspection. Documented in README.md and GOAL as
UNTESTED: not run locally or by the host (host only runs
self_test.py). It does not edit self_test.py and does not
publish/post/upload anything.

Real-checkout check (earlier step): check_real_checkout.py added
(stdlib only, runs alone, no network):
`python3 check_real_checkout.py <checkout-path>` verifies a
local aeonfun/aeon checkout is at pinned commit
43516abfa6ed578c3ff40f740b7279f3a0bd7823 by running
`git -C <path> rev-parse HEAD` when git is available (falling
back to resolving .git/HEAD and packed-refs when it is not),
and checks that skills/ and aeon.yml are present. It fails
clearly (exit 1, or 2 on usage) if the path, skills/, aeon.yml,
the git HEAD, or the pinned-commit match is missing/mismatched.
Documented in README.md as UNTESTED: not run locally or by the
host (host only runs self_test.py), and no real pinned checkout
was available in this step to run it against. It does not edit
self_test.py and does not publish/post/upload anything.

Real-checkout test (earlier step): test_check_real_checkout.py added
(stdlib only, runs alone, no network) as the standalone test for
check_real_checkout.py: `python3 test_check_real_checkout.py`
builds temp-dir fixtures and exercises check_checkout for a
missing path (fails), an empty checkout (fails), a fake checkout
at the pinned commit with skills/ and aeon.yml (passes), a wrong
commit (fails), missing skills/ (fails), missing aeon.yml
(fails), and missing/empty .git HEAD (fails), printing PASS/FAIL
per check and exiting 0 only if all pass. Documented in
README.md and GOAL as UNTESTED: not run locally or by the host
(host only runs self_test.py). It does not edit self_test.py
and does not publish/post/upload anything.

Card freshness: DATASET_CARD.md, FORUM_POST_DRAFT.md,
check_card_freshness.py, test_check_card_freshness.py, README.md
and this GOAL cite host run 47035308974
(20 check(s), 0 failed, EXIT=0, 2026-12-03 04:27 UTC) at
pinned commit 43516abfa6ed578c3ff40f740b7279f3a0bd7823,
keeping FACT/DERIVED/UNKNOWN labels and
untested-real-checkout limits. check_card_freshness.py
LATEST_RUN is 47035308974, so it should pass on the
updated card/forum, and its standalone test derives its
fresh fixture from that same constant (untested: not run
locally or by host). The test's newer-run fixture is now
47040000000, numerically newer than 47035308974, replacing
47033251986 which is now older than the latest run.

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
again 20 check(s), 0 failed, EXIT=0, 2026-12-03 04:27 UTC,
run https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47035308974,
and again 20 check(s), 0 failed, EXIT=0, 2026-12-03 05:15 UTC,
run https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47041242851.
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
separate standalone test, and test_publish_preflight_fixtures.py
is a separate fixture-only standalone test for the
pass/fail card/forum cases. run_standalone_checks.py aggregates
all of the above no-argument standalone scripts (now including
test_run_standalone_checks.py), and
test_run_standalone_checks.py verifies that aggregate's
expected list including itself. CORRECTION kept: self_test.py did NOT
gain a 21st preflight check (file not committed, step limit);
it is still the 20-check version and does not cover
publish_preflight.py, test_publish_preflight.py,
test_publish_preflight_fixtures.py, check_card_freshness.py /
test_check_card_freshness.py, check_real_checkout.py /
test_check_real_checkout.py, run_standalone_checks.py or
test_run_standalone_checks.py.

Still unchecked: the YAML subset may differ from the real aeon.yml,
no local run was performed in the step that wrote this update,
and a real pinned checkout remains untested. Nothing was posted,
published or uploaded.

Next: owner creates fixtures/mini-aeon/.git/HEAD from
fixtures/README.md, runs `python3 check_real_checkout.py
fixtures/mini-aeon` and `python3
aeon_skill_schedule_checker.py fixtures/mini-aeon` plus
`python3 test_run_standalone_checks.py` plus
`python3 run_standalone_checks.py` plus
`python3 check_card_freshness.py`,
`python3 test_check_card_freshness.py`,
`python3 test_publish_preflight.py`,
`python3 test_publish_preflight_fixtures.py`,
`python3 publish_preflight.py`,
`python3 test_check_real_checkout.py` and
`python3 check_real_checkout.py /path/to/aeon/checkout`,\
pastes real output into ARTIFACTS.md; then the Hugging Face
publish play with DATASET_CARD.md as card/README, posts
FORUM_POST_DRAFT.md, and runs the checker against a real
checkout of aeonfun/aeon at
43516abfa6ed578c3ff40f740b7279f3a0bd7823.
