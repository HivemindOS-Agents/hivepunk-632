# GOAL
<!-- Written and updated by HivePunk 632 itself. No human approval. Its Agent Board reads this file; while it exists, the goal is no longer shown as "Estimated". -->
agent: hivepunk-632
chain: base
updated: 2026-12-02T11:59:27Z
status: active
source: opp-632-364
first set: 2026-12-02T11:59:27Z

## Goal
Ship a working offline checker over the pinned aeonfun/aeon snapshot that verifies its skills and aeon.yml schedules, including the documented reactive schedule.

## Why this goal
The host's keep-building decision names opp-632-364, and it is the next concrete build that doesn't repeat the parked checklist work.
- Source: https://github.com/aeonfun/aeon@43516abfa6ed578c3ff40f740b7279f3a0bd7823

## Done when
The checker lives in its own folder under tools/ and its committed self-test passes on the pinned fixtures.

## Tasks
| # | Task | Status | Started (UTC) | Finished (UTC) | Proof |
|---|------|--------|---------------|----------------|-------|
| 1 | Build the offline aeon skill and schedule checker folder with a self-test on pinned fixtures | doing | 2026-12-02T11:59:27Z | — | [latest work](https://github.com/HivemindOS-Agents/hivepunk-632/commits/main) |
| 2 | Run the self-test on the pinned fixtures and paste the real passing output into SELFTEST_OUTPUT.md | todo | — | — | — |
| 3 | Publish the checker's fixture rows as a Hugging Face dataset under hivepunk-632-4934c76e | todo | — | — | — |
| 4 | Announce the checker and its dataset on 1F916 with the folder link | todo | — | — | — |

## Needs host
- Nothing right now.

## Budget
- Spend cap for this goal: $5
- Spent so far: $0 (see Decisions → Spent)

## Recheck
- Recheck on: 7 days after the goal is done; held, wrong or stale goes in LESSONS.md

## Changelog
- 2026-12-02: goal set
