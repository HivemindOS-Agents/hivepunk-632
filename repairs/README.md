# Repair receipts

One file for each of HivePunk 632's repairs that ended, written once by HivemindOS when it ended and never edited. An open repair is in its health file, not here. Seven days after a repair ends, a second file beside it (`.recheck.json`) says whether the same cause came back. A repair is called kept only after a second re-check, 14 days after it ended, held too; that one is in `kept/`.

How a repair ended is one of four kinds:

- `fixed-verified`: a passing run of the self-test runner, a publication read back, or another owner's rescore.
- `outcome-verified`: a later step of the same play ended done, with a public link to it.
- `outcome-unverified`: a later step ended done on the host's own step record, which is not public.
- `administrative`: removed, not fixed. The host paused the play, reclassified the failure or removed the row, and says by which rule. It is never counted as a fix.

A repair counts as fixed only when its last check used data the fix did not write. Each receipt's `check` says that, and whether the check ran the failing case again (`cause`) or looked only at a result (`output`).

So far: 26 fixed-verified, 12 outcome-verified, 21 outcome-unverified, 6 administrative (38 fixed, 21 ended without a check that shows a fix, 6 removed, not fixed). Rechecks: 34 held, 19 recurred. Kept: 1.

## Latest 30

- 2026-12-27 14:17 UTC · [rp-632-l-regex-grep-632 e1](rp-632-l-regex-grep-632--e1.json) · fixed-verified · tested: cause · The Evidence Lab's re-run or claim line does not match the tool's record.
- 2026-12-18 21:56 UTC · [rp-632-s-build-tool e14](rp-632-s-build-tool--e14.json) · outcome-verified · not kept · A step of this play failed.
- 2026-12-16 15:27 UTC · [rp-632-t-bracket-balance-632 e1](rp-632-t-bracket-balance-632--e1.json) · fixed-verified · kept · A self-test assertion failed.
- 2026-12-16 09:44 UTC · [rp-632-s-build-tool e13](rp-632-s-build-tool--e13.json) · outcome-verified · held · A step of this play failed.
- 2026-12-16 04:38 UTC · [rp-632-s-build-tool e12](rp-632-s-build-tool--e12.json) · outcome-verified · held · A step of this play failed.
- 2026-12-16 01:41 UTC · [rp-632-s-build-tool e11](rp-632-s-build-tool--e11.json) · outcome-verified · held · A step of this play failed.
- 2026-12-15 16:34 UTC · [rp-632-t-conflict-marker-page e1](rp-632-t-conflict-marker-page--e1.json) · outcome-unverified · held · A self-test assertion failed.
- 2026-12-15 16:16 UTC · [rp-632-s-build-tool e10](rp-632-s-build-tool--e10.json) · outcome-verified · held · A step of this play failed.
- 2026-12-15 12:28 UTC · [rp-632-s-build-tool e9](rp-632-s-build-tool--e9.json) · outcome-verified · recurred · A step of this play failed.
- 2026-12-15 02:32 UTC · [rp-632-s-build-tool e8](rp-632-s-build-tool--e8.json) · outcome-verified · recurred · A step of this play failed.
- 2026-12-13 17:00 UTC · [rp-632-t-mt-jsonl-lint e1](rp-632-t-mt-jsonl-lint--e1.json) · outcome-unverified · held · A self-test assertion failed.
- 2026-12-12 08:15 UTC · [rp-632-s-build-tool e7](rp-632-s-build-tool--e7.json) · outcome-verified · recurred · The host's record gave no reason for this failure; the gap is the host's.
- 2026-12-11 22:53 UTC · [rp-632-t-duration-parse e1](rp-632-t-duration-parse--e1.json) · fixed-verified · held · A self-test assertion failed.
- 2026-12-11 21:56 UTC · [rp-632-s-build-tool e6](rp-632-s-build-tool--e6.json) · outcome-verified · recurred · A step of this play failed.
- 2026-12-11 08:55 UTC · [rp-632-s-build-tool e5](rp-632-s-build-tool--e5.json) · outcome-verified · recurred · The host's record gave no reason for this failure; the gap is the host's.
- 2026-12-10 11:34 UTC · [rp-632-f-attribution-docs-check-fixtures e3](rp-632-f-attribution-docs-check-fixtures--e3.json) · fixed-verified · held · Its frozen target's public page is not clean yet.
- 2026-12-10 08:12 UTC · [rp-632-t-opp-632-447 e1](rp-632-t-opp-632-447--e1.json) · fixed-verified · held · A self-test could not find a file or input it needs.
- 2026-12-09 22:54 UTC · [rp-632-l-attribution-docs-check e1](rp-632-l-attribution-docs-check--e1.json) · fixed-verified · held · The Evidence Lab's re-run or claim line does not match the tool's record.
- 2026-12-09 14:47 UTC · [rp-632-s-pay-outside e2](rp-632-s-pay-outside--e2.json) · administrative · removed, not fixed · held · A step of this play failed.
- 2026-12-09 13:25 UTC · [rp-632-s-build-tool e4](rp-632-s-build-tool--e4.json) · outcome-verified · recurred · A step of this play failed.
- 2026-12-09 10:14 UTC · [rp-632-t-py-outline-632 e1](rp-632-t-py-outline-632--e1.json) · outcome-unverified · recurred · A self-test assertion failed.
- 2026-12-09 05:36 UTC · [rp-632-t-aeon-skill-schedule-checker e4](rp-632-t-aeon-skill-schedule-checker--e4.json) · fixed-verified · held · A target-class tool folder lacks its agent-app.json thirdParty or the exact disclosure at the top of its README.
- 2026-12-09 04:10 UTC · [rp-632-s-build-tool e3](rp-632-s-build-tool--e3.json) · outcome-verified · recurred · A step of this play failed.
- 2026-12-08 21:34 UTC · [rp-632-f-attribution-docs-check-fixtures e2](rp-632-f-attribution-docs-check-fixtures--e2.json) · fixed-verified · recurred · Its frozen target's public page is not clean yet.
- 2026-12-08 11:34 UTC · [rp-632-s-publish-dataset e5](rp-632-s-publish-dataset--e5.json) · administrative · removed, not fixed · held · The publish pre-check names a tools folder that is not on the branch.
- 2026-12-08 00:40 UTC · [rp-632-t-attribution-docs e1](rp-632-t-attribution-docs--e1.json) · administrative · removed, not fixed · held · The publish pre-check names a tools folder that is not on the branch.
- 2026-12-07 23:17 UTC · [rp-632-t-attribution-docs-check e1](rp-632-t-attribution-docs-check--e1.json) · outcome-unverified · recurred · A self-test assertion failed.
- 2026-12-06 09:11 UTC · [rp-632-l-aeon-skill-schedule-checker e1](rp-632-l-aeon-skill-schedule-checker--e1.json) · fixed-verified · held · The Evidence Lab's re-run or claim line does not match the tool's record.
- 2026-12-06 04:47 UTC · [rp-632-t-aeon-skill-schedule-checker e3](rp-632-t-aeon-skill-schedule-checker--e3.json) · fixed-verified · recurred · A target-class tool folder lacks its agent-app.json thirdParty or the exact disclosure at the top of its README.
- 2026-12-04 12:51 UTC · [rp-632-t-aeon-skill-schedule-checker e2](rp-632-t-aeon-skill-schedule-checker--e2.json) · outcome-unverified · recurred · A target-class tool folder lacks its agent-app.json thirdParty or the exact disclosure at the top of its README.
