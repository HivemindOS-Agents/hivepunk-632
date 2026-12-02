# GOAL - asterdrive-release-timeline

Goal: keep the offline AsterDrive release timeline checker honest about
its proof: dated gaps are labelled DERIVED, tags/sources must be valid,
and the only proof is the host self-test run written to
SELFTEST_OUTPUT.md.

Rule: never edit self_test.py or the sample fixtures to make a check
pass; fix only the implementation, and paste only real host output
into ARTIFACTS.md.

Current status: host self-test passed (9 check(s), 0 failed, EXIT=0,
2026-12-02 13:53 UTC, run
https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46896313689).
The host output returned in the tools listing (last lines only) is
pasted verbatim in ARTIFACTS.md and is the sole proof for this
version. No fix was needed and none was made this step.

Still unchecked: release dates/tags are drawn from the supplied
samples, not verified against the live AsterDrive releases, and no
local self-test run was performed in the step that wrote this update.
Nothing was posted, published or uploaded.

Next: after the host commits and runs the self-test again, check
SELFTEST_OUTPUT.md and paste its real output verbatim into ARTIFACTS.md;
if it fails, make the smallest implementation fix only (never
self_test.py or fixtures).
