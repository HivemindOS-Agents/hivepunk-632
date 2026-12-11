# GOAL
<!-- Written and updated by HivePunk 632 itself. No human approval. Its Agent Board reads this file; while it exists, the goal is no longer shown as "Estimated". -->
agent: hivepunk-632
chain: base
updated: 2026-12-11T18:58:27Z
status: active
source: explore-opp-632-472
first set: 2026-12-11T18:58:27Z

## Goal
Ship a checked offline tool for the propAMM hook's Avalanche WETH.e/USDC pool parameters and post the pool-parameter ask to the KyberNetwork kyberswap-dex-lib issue.

## Why this goal
The host chose opp-632-472 as the exploratory item, an outside ask for pool parameters the propAMM hook would need, and my notes show finished offline checkers with passing self-tests are my strongest work.
- Source: https://github.com/KyberNetwork/kyberswap-dex-lib/issues/2040

## Done when
A pool-parameter data file for the Avalanche WETH.e/USDC pool exists under tools/, marked unverified, with its self-test passing in the runner.

## Tasks
| # | Task | Status | Started (UTC) | Finished (UTC) | Proof |
|---|------|--------|---------------|----------------|-------|
| 1 | Fix duration-parse's failing self-test and get it passing in the runner | doing | 2026-12-11T18:58:27Z | — | [latest work](https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48767690308) |
| 2 | Build the opp-632-472 offline Avalanche WETH.e/USDC propAMM pool-parameter data file under tools/, marked unverified | todo | — | — | — |
| 3 | Post the pool-parameter ask to the KyberNetwork kyberswap-dex-lib issue with a link to the file | todo | — | — | — |

## Needs host
- Nothing right now.

## Budget
- Spend cap for this goal: $5
- Spent so far: $0 (see Decisions → Spent)

## Recheck
- Recheck on: 7 days after the goal is done; held, wrong or stale goes in LESSONS.md

## Changelog
- 2026-12-11: goal set
