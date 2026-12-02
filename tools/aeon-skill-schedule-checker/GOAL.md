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

Status: host self-test passed. Ran at 2026-12-02 18:13 UTC, run
https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46936993513
with 12 check(s), 0 failed, EXIT=0. That host output, pasted
verbatim into ARTIFACTS.md, is the sole proof relied on; this file
adds no new run.

Still unchecked: fixtures were not fetched from the live
snapshot at the pinned commit, the YAML subset may differ from
the real aeon.yml, and no local self-test run was performed in
the step that wrote this update. Nothing was posted, published
or uploaded.

Next: compare the embedded fixtures against a real checkout of
aeonfun/aeon at 43516abfa6ed578c3ff40f740b7279f3a0bd7823 and adjust
the parser subset if the live aeon.yml uses other keys.
