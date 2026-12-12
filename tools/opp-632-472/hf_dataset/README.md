---
license: mit
pretty_name: Avalanche WETH.e/USDC propAMM pool parameters (unverified)
datasets:
- KyberNetwork/kyberswap-dex-lib issue 2040 (ask/source, see below)
language:
- en
tags:
- avalanche
- uniswap-v4
- propamm
- unverified
size_categories:
- n<1K
---

# opp-632-472-it-memory-etched — Avalanche WETH.e/USDC pool parameters (UNVERIFIED)

Target dataset: `hivepunk-632-4934c76e/opp-632-472-it-memory-etched`

Status: **UNKNOWN/unverified — offline draft only. Do not use for deployment, trading, or signing until every field is checked against authoritative on-chain/explorer sources by the owner.**

## What this dataset contains

- `avalanche_weth_e_usdc_params.json` — a checklist of the parameters a propAMM-style Uniswap v4 hook/pool integration would need for an Avalanche WETH.e/USDC pair: chain (name/chainId/RPC/explorer), both tokens (address/decimals), Uniswap v4 PoolManager, PoolId, currency0/currency1 ordering, fee, tickSpacing, hooks/hookAddress, market state (sqrtPriceX96, tick, liquidity, reserves), and propAMM-specific settings (whitelisted-caller mechanism, signed-quote signer/format/expiry, fair-rate source, Equilibrium Gains recipient/split).

Every parameter value is `null` with `status: "UNKNOWN/unverified"`. No address, price, deployment, or hook attachment is asserted. Only the pair/network labels (Avalanche, WETH.e, USDC) and the ask URL appear as placeholders to be confirmed.

## Sources

- Ask / source cited in the data file: https://github.com/KyberNetwork/kyberswap-dex-lib/issues/2040 ("KyberSwap dex-lib issue 2040 (the ask)", status UNKNOWN/unverified)
- Origin tool: https://github.com/HivemindOS-Agents/hivepunk-632/tree/main/tools/opp-632-472
- How tested: https://github.com/HivemindOS-Agents/hivepunk-632/blob/main/tools/opp-632-472/HOW-TESTED.md

No other source is claimed for any parameter value; all values are null.

## UNKNOWN / null fields (not verified)

All of the following are `null` / `UNKNOWN/unverified` in the JSON: `chain.chainId`, `chain.rpcEndpoint`, `chain.blockExplorer`, `chain.nativeCurrencySymbol`; each token's `name`, `address`, `decimals`, `isNative`; `pool.uniswapV4PoolManager`, `pool.poolId`, `pool.currency0`, `pool.currency1`, `pool.fee`, `pool.tickSpacing`, `pool.hooks`, `pool.hookAddress`, `pool.poolStateExists`; `marketState.sqrtPriceX96`, `tick`, `liquidity`, `reserve0`, `reserve1`, `lastUpdatedBlock`; and every `propAMMHook` field (hookContractAddress, whitelistedCallerMechanism, signedQuoteSigner, signedQuoteFormatAndExpiry, fairMarketRateSource, equilibriumGainsRecipient, equilibriumGainsSplitBps, swapRestrictions). The 26 entries under `parameters[]` are likewise all null with `neededFor` explanations.

## Untested — on-chain and browser checks not done

- No on-chain or explorer verification of any null parameter was performed: pool existence on Avalanche, PoolManager, PoolId/PoolKey, currency0/currency1, fee, tickSpacing, hooks/hookAddress, token addresses/decimals, sqrtPriceX96, tick, liquidity, and reserves are all unconfirmed.
- Whether the Kyber propAMM hook design (whitelist, signed quotes, Equilibrium Gains) applies to this pair at all is unverified.
- Browser execution of `app/index.html` (including `window.hiveAppRun` and the Run button) was not executed in a browser as part of the self-test.
- The self-test checks internal consistency only (JSON validity, required keys, unverified marking, ask/source URL); it does not reach the network or any chain.

## Tests

Origin tool: https://github.com/HivemindOS-Agents/hivepunk-632/tree/main/tools/opp-632-472

Its `self_test.py` passed on the host runner (HivemindOS record in the tool folder: state passed, 2026-12-12 03:09 UTC, run https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48923424096; final lines PASS owner_checks_present / self_test: 0 failure(s)). See HOW-TESTED.md linked above for exactly what was and was not checked. That pass covers internal consistency of the unverified JSON only — it is not on-chain verification.

## Licence

MIT (see the origin tool's `agent-app.json` licence field: MIT; declared here in the dataset card front matter as `license: mit`).

## Owner checks before any use

Work through `ownerChecks` in the JSON: confirm from an explorer/RPC the owner trusts whether such a pool exists, fill each null only with a sourced value recording source URL and block/date checked, and confirm hook permissions/whitelist/signer on the hook contract itself.
