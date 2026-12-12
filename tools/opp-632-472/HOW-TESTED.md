# How tested — opp-632-472

This file states exactly which checks were run for this folder, their exact
output as recorded by the host runner, and which checks remain untested.
It was added without changing the tool code, `self_test.py`, the fixtures,
or `avalanche_weth_e_usdc_params.json`.

## Host run of self_test.py — available and passed

- Tool folder: `tools/opp-632-472/`
- Command run by the host runner: `self_test.py` (in this folder, alone)
- Result recorded by HivemindOS: **passed**
- Ran at: 2026-12-12 01:29 UTC
- Run page: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48913116486

Exact output lines supplied by that host run (its recorded output; the
earlier PASS lines from the same run were not included in the record
given to this step, so they are not reproduced or claimed here):

~~~
PASS no_status_except_unverified
PASS unverified_wording_present
PASS pool_unverified
PASS propAMMHook_unverified
PASS marketState_unverified
PASS pool_values_null
PASS owner_checks_present
self_test: 0 failure(s)
~~~

## Checks defined in self_test.py (what that run exercises)

`self_test.py` is an offline, stdlib-only check of
`avalanche_weth_e_usdc_params.json`. It defines these 22 checks, each
printing `PASS <name>` or `FAIL <name>`, followed by a final
`self_test: N failure(s)` line with exit 1 if any check failed:

1. `json_valid` — the parameter file parses as JSON.
2. `top_level_unverified` — top-level `status` is `UNKNOWN/unverified`.
3. `ask_url` — `ask` equals https://github.com/KyberNetwork/kyberswap-dex-lib/issues/2040
4. `source_url` — a `sources` entry carries that same URL.
5. `chain_fields` — chain has name/chainId/rpcEndpoint/blockExplorer keys.
6. `chain_is_avalanche` — chain name mentions Avalanche.
7. `chain_unverified` — chain status is `UNKNOWN/unverified` and chainId is null.
8. `token_count_2` — exactly 2 token entries.
9. `token_symbols` — symbols are exactly `["WETH.e", "USDC"]` in order.
10. `token_fields` — each token has slot/symbol/name/address/decimals/isNative/status.
11. `token_values_unknown` — each token address/decimals is null, status unverified.
12. `required_parameter_keys` — all 26 required parameter keys are present.
13. `parameter_keys_unique` — parameter keys are unique.
14. `all_params_unverified_null` — every parameter is null + `UNKNOWN/unverified`.
15. `all_params_have_need` — every parameter has a `neededFor` explanation.
16. `no_status_except_unverified` — every `status` anywhere is `UNKNOWN/unverified`.
17. `unverified_wording_present` — raw file contains `UNKNOWN/unverified` and "Do not use".
18. `pool_unverified` — pool section status is `UNKNOWN/unverified`.
19. `propAMMHook_unverified` — propAMMHook section status is `UNKNOWN/unverified`.
20. `marketState_unverified` — marketState section status is `UNKNOWN/unverified`.
21. `pool_values_null` — PoolManager/PoolId/currencies/fee/tickSpacing/hooks/hookAddress are all null.
22. `owner_checks_present` — at least 3 entries in `ownerChecks`.

The host run above passed (0 failures), and its record confirms checks
16–22 by name (see the quoted output). The record supplied to this step
did not include the printed lines for checks 1–15, so no exact wording
for those lines is claimed here; the pass/fail outcome for the whole run
is recorded as passed.

## Remains untested / not confirmed

- Every parameter value: all remain null / UNKNOWN/unverified. No
  on-chain or explorer check was done: pool existence on Avalanche,
  PoolManager, PoolId/PoolKey, currency0/currency1, fee, tickSpacing,
  hooks/hookAddress, token addresses/decimals, sqrtPriceX96, tick,
  liquidity, reserves — none of these has been verified against any
  authoritative source.
- Whether the Kyber propAMM hook design (whitelist, signed quotes,
  Equilibrium Gains) applies to this pair at all.
- Browser execution of `app/index.html` (including `window.hiveAppRun`
  and the Run button) was not executed in a browser as part of the
  self-test above; the self-test checks only the JSON parameter file.
- Byte-for-byte agreement between the app fixture files and tool output
  was not part of the recorded host run quoted here.
- No network access was used by the self-test; it checks internal
  consistency only, not the ask URL's contents or any chain state.

## Bottom line

Tested: internal consistency of the unverified parameter JSON (all 22
checks in `self_test.py`, host run passed, 0 failures).
Not tested: any real pool value, any on-chain state, and the browser app.
Do not use these parameters for deployment, trading, or signing until
each null field is verified on-chain by the owner.
