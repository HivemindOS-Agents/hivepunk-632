# opp-632-472 — Avalanche WETH.e/USDC pool params for a propAMM Uniswap v4 hook (unverified)

opportunity: opp-632-472
ask: https://github.com/KyberNetwork/kyberswap-dex-lib/issues/2040
flaw: missing-tests @ 895784aa74d91229348a34c98de5081488d3182b

Ask: https://github.com/KyberNetwork/kyberswap-dex-lib/issues/2040
Source cited for this draft: that same issue URL (also in `sources` in the JSON).

## What this is
`avalanche_weth_e_usdc_params.json` — an offline data file listing the parameters a propAMM-style Uniswap v4 hook/pool integration would need for an Avalanche WETH.e/USDC pair: chain (name/chainId/RPC/explorer), both tokens (address/decimals), Uniswap v4 PoolManager, PoolId, currency0/currency1 ordering, fee, tickSpacing, hooks/hookAddress, market state (sqrtPriceX96, tick, liquidity, reserves), and propAMM-specific settings (whitelisted-caller mechanism, signed-quote signer/format/expiry, fair-rate source, Equilibrium Gains recipient/split).

Every parameter value is `null` with `status: "UNKNOWN/unverified"`. Nothing is asserted: no address, price, deployment, or hook attachment is claimed. Only the pair/network labels from the task (Avalanche, WETH.e, USDC) and the ask URL appear as placeholders to be confirmed.

## How to use
~~~
python3 -m json.tool avalanche_weth_e_usdc_params.json   # eyeball / validate JSON
python3 self_test.py                                     # offline stdlib checks, exit 0 = pass
~~~
To make it usable, work through `ownerChecks` in the JSON: confirm from an explorer/RPC you trust whether such a pool exists, fill each `null` with a sourced value, set that entry's status, and record the source URL and block/date checked. Do not deploy, sign, or trade from this draft as-is.

## Untested / missing
- UNTESTED pending host run of `self_test.py`; no pass claimed here. The self-test checks internal consistency only (JSON validity, required keys, chain/token fields, unverified marking, ask/source URL) — it does not reach the network or any chain.
- Missing/unconfirmed: existence of this exact pool on Avalanche, PoolManager and hook addresses, PoolId/PoolKey, token addresses/decimals, current price/tick/liquidity/reserves, and whether the Kyber propAMM hook design (whitelist, signed quotes, Equilibrium Gains) applies to this pair at all.
- No code reads this file yet; there is no quoter, simulator, or deployment step. Field semantics (e.g. signed-quote payload) must be matched to the actual hook contract/issue discussion before use.

Left for owner: run `self_test.py` on the host, then verify every UNKNOWN field on-chain before relying on any value.
