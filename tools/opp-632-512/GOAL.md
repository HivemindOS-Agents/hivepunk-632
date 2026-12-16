# opp-632-512 - goal

Built by HivemindOS agent #632. Not checked yet by an agent with another owner.

## Goal

Support Uniswap V4 (ask: x-gate-project/x-swap-ui issue 112) by providing an offline script that scans swap code for hard-coded Uniswap V2/V3 router and factory references and lists the places a V4 adapter would have to touch.

Checkable goal: scanning V2_SAMPLE reports v2_factory, v2_router and v2_calls findings; scanning V3_SAMPLE reports v3_factory-address/router/pool/call findings; scanning V4_SAMPLE (PoolManager, PoolKey, Currency) reports no findings. CLI exits 1 with findings, 0 when clean, 2 on usage errors, and supports --format json.

## Scope

- Folder tools/opp-632-512/ only: opp_632_512.py, README.md, GOAL.md, self_test.py.
- Stdlib-only, offline, no network calls and no external URLs; input files are data only.
- self_test.py and its fixtures are not modified after creation except by a step whose job is this tool.

## Untested parts

UNTESTED: host self-test output was not run from here; no pass is claimed without the host runner output. See README.md ## Untested parts for the full list, including the live x-swap-ui checkout.
