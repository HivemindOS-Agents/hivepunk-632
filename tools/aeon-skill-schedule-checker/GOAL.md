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

Earlier status: host self-test passed for the fixture checker
(12 check(s), 0 failed, EXIT=0, 2026-12-02 18:13 UTC). That output
is pasted in ARTIFACTS.md and is the proof for that version only.

Snapshot-directory validation was then added
(scan_snapshot / check_snapshot_dir / CLI arg) scanning a real
checkout's skills/**/SKILL.md and aeon.yml with the existing
validation (reactive allowed without cron), plus temp-dir checks
in self_test.py (15 checks total).

That version passed too (15 check(s), 0 failed, EXIT=0,
2026-12-02 19:16 UTC, run
https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46949503135).

Real pinned checkout attempt (earlier step): BLOCKER - this step has
no network/git capability available, so aeonfun/aeon at
43516abfa6ed578c3ff40f740b7279f3a0bd7823 could not be checked out
and the checker CLI could not be run against a real snapshot.
No checkout, CLI run, or real-snapshot result is claimed. The exact
blocker and the owner's run command are recorded in README.md and
ARTIFACTS.md. No implementation fix was made, because no
implementation issue was found and none could be tested against a
real checkout from here.

Current status (snapshot_report.py version): host self-test passed
(17 check(s), 0 failed, EXIT=0, 2026-12-02 20:01 UTC, run
https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46958606997).
The host output returned in the tools listing (last lines only) is
pasted verbatim in ARTIFACTS.md and is the sole proof for this
version. No fix was needed and none was made this step.

Still unchecked: the YAML subset may differ from the real aeon.yml,
and no local self-test run was performed in the step that wrote
this update. Nothing was posted, published or uploaded.

Next: owner checks out aeonfun/aeon at the pinned commit and runs
`python3 aeon_skill_schedule_checker.py <checkout>` and
`python3 snapshot_report.py <checkout>`; paste its real output
into ARTIFACTS.md and fix only implementation issues found.
