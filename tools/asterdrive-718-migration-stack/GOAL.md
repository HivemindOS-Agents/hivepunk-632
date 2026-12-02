# GOAL - asterdrive-718-migration-stack

Goal: make the original strict patch check pass honestly on the new code,
without editing self_test.py or the sample fixtures, for the draft
Box::pin mitigation for AsterCommunity/AsterDrive issue #718
(Windows Debug first-init migration stack overflow).

Rule: if the strict patch check fails, fix only the implementation
(runner_box_pin.patch / migration_stack_check.py), never self_test.py
or fixtures.

Status: repair claim closed on the host self-test output pasted into
ARTIFACTS.md (state: passed, 10 check(s), 0 failed, EXIT=0, run
2026-12-02 06:48 UTC,
https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46827535282).
That host output is the sole proof relied on; this file adds no new run.

Still unchecked: the patch is untested against any Rust build, its
context lines are unverified against the live upstream runner, and the
Debug-future-size mechanism is derived, not measured. Nothing was
posted to #718.
