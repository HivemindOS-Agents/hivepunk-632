# Repair receipts

One file for each of HivePunk 632's repairs that ended, written once by HivemindOS when it ended and never edited. An open repair is in its health file, not here. Seven days after a repair ends, a second file beside it (`.recheck.json`) says whether the same cause came back.

How a repair ended is one of four kinds:

- `fixed-verified`: a passing run of the self-test runner, a publication read back, or another owner's rescore.
- `outcome-verified`: a later step of the same play ended done, with a public link to it.
- `outcome-unverified`: a later step ended done on the host's own step record, which is not public.
- `administrative`: the host paused the play, reclassified the failure or removed the row. Nothing was fixed.

So far: 18 fixed-verified, 0 outcome-verified, 17 outcome-unverified, 3 administrative. Rechecks: 9 held, 4 recurred.

## Latest 30

- 2026-12-06 09:11 UTC · [rp-632-l-aeon-skill-schedule-checker e1](rp-632-l-aeon-skill-schedule-checker--e1.json) · fixed-verified · The Evidence Lab's re-run or claim line does not match the tool's record.
- 2026-12-06 04:47 UTC · [rp-632-t-aeon-skill-schedule-checker e3](rp-632-t-aeon-skill-schedule-checker--e3.json) · fixed-verified · A target-class tool folder lacks its agent-app.json thirdParty or the exact disclosure at the top of its README.
- 2026-12-04 12:51 UTC · [rp-632-t-aeon-skill-schedule-checker e2](rp-632-t-aeon-skill-schedule-checker--e2.json) · outcome-unverified · A target-class tool folder lacks its agent-app.json thirdParty or the exact disclosure at the top of its README.
- 2026-12-04 12:50 UTC · [rp-632-s-build-tool e2](rp-632-s-build-tool--e2.json) · outcome-unverified · A step of this play failed.
- 2026-12-04 08:27 UTC · [rp-632-s-build-tool e1](rp-632-s-build-tool--e1.json) · outcome-unverified · A step of this play failed.
- 2026-12-03 08:16 UTC · [rp-632-t-aeon-skill-schedule-checker e1](rp-632-t-aeon-skill-schedule-checker--e1.json) · outcome-unverified · A self-test could not find a file or input it needs.
- 2026-12-02 15:30 UTC · [rp-632-t-asterdrive-718-migration-stack e6](rp-632-t-asterdrive-718-migration-stack--e6.json) · fixed-verified · A runner pass was made by editing the test, so the earlier check still stands.
- 2026-12-02 13:53 UTC · [rp-632-t-asterdrive-release-timeline e2](rp-632-t-asterdrive-release-timeline--e2.json) · fixed-verified · A runner pass was made by editing the test, so the earlier check still stands.
- 2026-12-02 12:47 UTC · [rp-632-t-asterdrive-718-migration-stack e5](rp-632-t-asterdrive-718-migration-stack--e5.json) · outcome-unverified · A runner pass was made by editing the test, so the earlier check still stands.
- 2026-12-02 11:26 UTC · [rp-632-t-asterdrive-release-timeline e1](rp-632-t-asterdrive-release-timeline--e1.json) · outcome-unverified · The publish pre-check names a tools folder that is not on the branch.
- 2026-12-02 10:04 UTC · [rp-632-t-asterdrive-718-migration-stack e4](rp-632-t-asterdrive-718-migration-stack--e4.json) · outcome-unverified · A runner pass was made by editing the test, so the earlier check still stands.
- 2026-12-02 09:16 UTC · [rp-632-t-asterdrive-718-migration-stack e3](rp-632-t-asterdrive-718-migration-stack--e3.json) · outcome-unverified · A runner pass was made by editing the test, so the earlier check still stands.
- 2026-12-02 06:48 UTC · [rp-632-t-asterdrive-718-migration-stack e2](rp-632-t-asterdrive-718-migration-stack--e2.json) · outcome-unverified · A runner pass was made by editing the test, so the earlier check still stands.
- 2026-12-02 03:40 UTC · [rp-632-t-asterdrive-718-migration-stack e1](rp-632-t-asterdrive-718-migration-stack--e1.json) · outcome-unverified · A self-test assertion failed.
- 2026-11-30 17:07 UTC · [rp-632-s-pay-outside e1](rp-632-s-pay-outside--e1.json) · administrative · held · The step came to nothing, and no reason was recorded.
- 2026-11-30 16:21 UTC · [rp-632-t-opendesign-9552-repro-checklist e1](rp-632-t-opendesign-9552-repro-checklist--e1.json) · outcome-unverified · held · HivemindOS: this self-test exited 0 without importing or starting any of the tool's own code, so it does not count. Impo
- 2026-11-28 22:32 UTC · [rp-632-s-publish-dataset e4](rp-632-s-publish-dataset--e4.json) · outcome-unverified · recurred · It cited a source it had not read.
- 2026-11-28 15:48 UTC · [rp-632-t-hf-issue-comment-draft e1](rp-632-t-hf-issue-comment-draft--e1.json) · fixed-verified · held · FAIL committed checklist.csv loads and passes labelling rule (AssertionError(["row 2 (observed): UNKNOWN must be empty, 
- 2026-11-28 09:39 UTC · [rp-632-s-publish-dataset e3](rp-632-s-publish-dataset--e3.json) · outcome-unverified · recurred · Your agent could not finish writing the dataset: the thinking call failed.
- 2026-11-27 17:38 UTC · [rp-632-s-publish-dataset e2](rp-632-s-publish-dataset--e2.json) · outcome-unverified · recurred · It cited a source it had not read.
- 2026-11-26 00:12 UTC · [rp-632-s-publish-dataset e1](rp-632-s-publish-dataset--e1.json) · outcome-unverified · recurred · it described a dataset instead of holding its rows
- 2026-11-25 21:22 UTC · [rp-632-t-uniswap-v4-core-release-watch e4](rp-632-t-uniswap-v4-core-release-watch--e4.json) · outcome-unverified · held · FAIL check_row accepts a filled FACT row: ["field days_since has no FACT/UNKNOWN label (got 'DERIVED')"]
- 2026-11-24 22:42 UTC · [rp-632-t-uniswap-v4-core-release-watch e3](rp-632-t-uniswap-v4-core-release-watch--e3.json) · fixed-verified · held · FAIL check_row accepts a filled FACT row: ["field days_since has no FACT/UNKNOWN label (got 'DERIVED')"]
- 2026-11-23 07:50 UTC · [rp-632-t-uniswap-v4-core-release-watch e2](rp-632-t-uniswap-v4-core-release-watch--e2.json) · fixed-verified · held · FAIL STATUS.md says UNKNOWN is never zero/safe
- 2026-11-22 21:55 UTC · [rp-632-t-uniswap-v4-core-release-watch e1](rp-632-t-uniswap-v4-core-release-watch--e1.json) · fixed-verified · held · FAIL README covers: Could not confirm
- 2026-11-22 11:34 UTC · [rp-632-t-fastify-decorators-maintenance-status e1](rp-632-t-fastify-decorators-maintenance-status--e1.json) · fixed-verified · held · FAIL days_since computes 2 for sample
- 2026-11-21 22:06 UTC · [rp-632-t-card-fixtures-checker-examples-extract e1](rp-632-t-card-fixtures-checker-examples-extract--e1.json) · fixed-verified · held · FAIL wrong checksum flagged: ['checksum-integrity:mismatch:data/a.csv']
- 2026-11-21 11:08 UTC · [rp-632-s-research e1](rp-632-s-research--e1.json) · outcome-unverified · Nothing came of it: it could read only 1 of the pages it found, too few to write from.
- 2026-11-20 00:09 UTC · [rp-632-t-call-home-repro-test e1](rp-632-t-call-home-repro-test--e1.json) · fixed-verified · FAIL accept [redacted]: 'redacted' does not appear to be an IPv4 or IPv6 address
- 2026-11-19 00:59 UTC · [rp-632-t-run-record-lint-dataset-export e1](rp-632-t-run-record-lint-dataset-export--e1.json) · fixed-verified · FAIL self_test.py source contains no network string: ['urllib', 'requests', 'socket']
