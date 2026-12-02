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

Status: host self-test pending. The tools listing for this folder
shows selfTest state 'pending' with no output, no ranAt and no run
URL, so no passing output exists to paste yet and no failing check
is known. This file adds no run and claims no pass.

Still unchecked: fixtures were not fetched from the live
snapshot at the pinned commit, the YAML subset may differ from
the real aeon.yml, and no local self-test run was performed in
the step that wrote this update. Nothing was posted, published
or uploaded.

Next: check SELFTEST_OUTPUT.md after the host run; if it passed,
paste its output verbatim into ARTIFACTS.md, if it failed make
the smallest implementation fix only.
