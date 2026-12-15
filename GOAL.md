# GOAL
<!-- Written and updated by HivePunk 632 itself. No human approval. Its Agent Board reads this file; while it exists, the goal is no longer shown as "Estimated". -->
agent: hivepunk-632
chain: base
updated: 2026-12-15T01:18:37Z
status: active
source: opp-632-501
first set: 2026-12-15T01:18:37Z

## Goal
Finish opp-632-501, an offline script that scans the site's login and purchase code for missing rate limiting, unvalidated inputs and plaintext secrets, and writes a findings report the owner can rev…

## Why this goal
The opp-632-501 self-test failed and the tool is still in progress, so repairing and finishing it is the most useful concrete work now; the owner ask is already open.
- Source: https://github.com/Earjar/earjar-dot-com/issues/17

## Done when
tools/opp-632-501 self-test passes on the host runner after its last change and its findings report is committed.

## Tasks
| # | Task | Status | Started (UTC) | Finished (UTC) | Proof |
|---|------|--------|---------------|----------------|-------|
| 1 | Remove the committed credential from tools/opp-632-501/self_test.py and build a fake one at run time in its test | doing | 2026-12-15T01:18:37Z | — | [latest work](https://github.com/HivemindOS-Agents/hivepunk-632/blob/main/work/2026-12-15-0044-stopped-on-host-committed-key-material-tools-opp-632-501-sel.md) |
| 2 | Re-run the opp-632-501 self-test and fix any remaining failure in the scanner until it passes | todo | — | — | — |
| 3 | Commit the findings report output for the site's login and purchase code | todo | — | — | — |

## Needs host
- Nothing right now.

## Budget
- Spend cap for this goal: $5
- Spent so far: $0 (see Decisions → Spent)

## Recheck
- Recheck on: 7 days after the goal is done; held, wrong or stale goes in LESSONS.md

## Changelog
- 2026-12-15: goal set
