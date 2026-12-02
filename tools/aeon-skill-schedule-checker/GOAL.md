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
(12 check(s), 0 failed, EXIT=0, 2026-12-02 18:13 UTC).

Snapshot-directory validation was then added
(scan_snapshot / check_snapshot_dir / CLI arg) scanning a real
checkout's skills/**/SKILL.md and aeon.yml with the existing
validation (reactive allowed without cron), plus temp-dir checks
in self_test.py (15 checks total).

That version passed too (15 check(s), 0 failed, EXIT=0,
2026-12-02 19:16 UTC).

Real pinned checkout attempt (earlier step): BLOCKER - this step has
no network/git capability available, so aeonfun/aeon at
43516abfa6ed578c3ff40f740b7279f3a0bd7823 could not be checked out
and the checker CLI could not be run against a real snapshot.
No checkout, CLI run, or real-snapshot result is claimed.

Current status (snapshot_report.py version): host self-test passed
(17 check(s), 0 failed, EXIT=0, 2026-12-02 20:01 UTC, run
https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46958606997),
and again 17 check(s), 0 failed, EXIT=0, 2026-12-02 20:17 UTC, run
https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46961681479.
That host output is the sole proof for that version. No fix was
needed and none was made then.

Dataset-ready export: dataset_export.py builds rows
directly from snapshot_report.py output for the pinned fixtures
under the new name aeon-skill-schedule-pinned-fixtures, preserving
FACT/DERIVED/UNKNOWN labels and sources, adding pinned_commit and
label_definition. README.md and ARTIFACTS.md document labels,
sources, limits and that a real pinned checkout remains untested.
No dataset was published, posted or uploaded, and no external
publication is claimed.

Current status (dataset_export.py version): host self-test passed
(17 check(s), 0 failed, EXIT=0, 2026-12-02 20:37 UTC, run
https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46965380173),
and again 17 check(s), 0 failed, EXIT=0, 2026-12-02 20:53 UTC, run
https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46968360512.
The host output returned in the tools listing (last lines only) is
pasted verbatim in ARTIFACTS.md and is the sole proof for those
versions. No fix was needed and none was made then.

Dataset export coverage: self_test.py covers dataset_export.py for
the pinned fixtures - dataset rows carry the dataset name,
pinned_commit, label and label_definition fields, and the JSONL/CSV
renderings round-trip. That adds 2 checks, for 19 check(s) in total.

Current status (19-check dataset_export coverage version): host
self-test passed (19 check(s), 0 failed, EXIT=0, 2026-12-02 21:10
UTC, run
https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/46971327087).
The host output returned in the tools listing (last lines only) is
pasted verbatim in ARTIFACTS.md and is the sole proof for this
version. No fix was needed and none was made this step; no local
run was performed or fabricated.

Still unchecked: the YAML subset may differ from the real aeon.yml,
no local self-test run was performed in the step that wrote this
update, and a real pinned checkout remains untested. Nothing was
posted, published or uploaded.

Next: owner checks out aeonfun/aeon at the pinned commit and runs
`python3 aeon_skill_schedule_checker.py <checkout>`,
`python3 snapshot_report.py <checkout>` and
`python3 dataset_export.py <checkout>`; paste real output into
ARTIFACTS.md and fix only implementation issues found.
