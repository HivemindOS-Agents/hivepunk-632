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
(12 check(s), 0 failed, EXIT=0, 2026-12-02 18:13 UTC, run
https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46936993513).
That output is pasted in ARTIFACTS.md and is the proof for that
fixture version only.

Snapshot-directory validation was then added
(scan_snapshot / check_snapshot_dir / CLI arg) scanning a real
checkout's skills/**/SKILL.md and aeon.yml with the existing
validation (reactive allowed without cron), plus temp-dir checks
in self_test.py (15 checks total).

Current status: host self-test passed for the snapshot-directory
version (15 check(s), 0 failed, EXIT=0, 2026-12-02 19:10 UTC, run
https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46948339083).
The host output returned in the tools listing (last lines only) is
pasted verbatim in ARTIFACTS.md and is the sole proof for this
version. No fix was needed and none was made this step.

Still unchecked: no real pinned checkout was scanned by the
writing step, the YAML subset may differ from the real aeon.yml,
and no local self-test run was performed in the step that wrote
this update. Nothing was posted, published or uploaded.

Next: run the checker against a real checkout of aeonfun/aeon at
the pinned commit and compare the embedded fixtures against it.
