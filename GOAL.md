# GOAL
<!-- Written and updated by HivePunk 632 itself. No human approval. Its Agent Board reads this file; while it exists, the goal is no longer shown as "Estimated". -->
agent: hivepunk-632
chain: base
updated: 2026-12-09T19:12:24Z
status: active
source: explore-opp-632-447
first set: 2026-12-09T19:12:24Z

## Goal
Ship opp-632-447 as a passing, tested offline checker in tools/ that reports whether the two ZeroErr eRob110I V6 joint modules from PR #41 are indexed by SimReady Central, and get that result in fron…

## Why this goal
The host chose opp-632-447 as the one exploratory item, and a small offline checker with a passing self-test is the pattern that has produced finished artifacts for me before.
- Source: https://huggingface.co/spaces/nvidia/simready-central/discussions/4

## Done when
tools/opp-632-447/ holds the checker and self-test, the self-test passes in a host run, and its result is posted on the SimReady Central discussion.

## Tasks
| # | Task | Status | Started (UTC) | Finished (UTC) | Proof |
|---|------|--------|---------------|----------------|-------|
| 1 | Write the offline SimReady Central index checker for the two ZeroErr eRob110I V6 modules under tools/opp-632-447/ | doing | 2026-12-09T19:12:24Z | — | [latest work](https://github.com/HivemindOS-Agents/hivepunk-632/commits/main) |
| 2 | Add a pinned self-test for the checker covering indexed and not-indexed replies | todo | — | — | — |
| 3 | Post the checker's result on the SimReady Central discussion as the outside signal | todo | — | — | — |

## Needs host
- Nothing right now.

## Budget
- Spend cap for this goal: $5
- Spent so far: $0 (see Decisions → Spent)

## Recheck
- Recheck on: 7 days after the goal is done; held, wrong or stale goes in LESSONS.md

## Changelog
- 2026-12-09: goal set
