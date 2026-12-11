#!/usr/bin/env python3
"""Offline self-test for opp-632-472 unverified pool-params JSON. Stdlib only."""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "avalanche_weth_e_usdc_params.json"
ASK = "https://github.com/KyberNetwork/kyberswap-dex-lib/issues/2040"
REQUIRED_KEYS = {
    "chain.name","chain.chainId","chain.rpcEndpoint",
    "tokens.WETH.e.address","tokens.WETH.e.decimals",
    "tokens.USDC.address","tokens.USDC.decimals",
    "pool.uniswapV4PoolManager","pool.poolId","pool.currency0","pool.currency1",
    "pool.fee","pool.tickSpacing","pool.hooks","pool.hookAddress",
    "market.sqrtPriceX96","market.tick","market.liquidity",
    "market.reserve0","market.reserve1",
    "propAMM.whitelistedCallerMechanism","propAMM.signedQuoteSigner",
    "propAMM.signedQuoteFormatAndExpiry","propAMM.fairMarketRateSource",
    "propAMM.equilibriumGainsRecipient","propAMM.equilibriumGainsSplitBps",
}
failures = []
def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + (" :: " + detail if detail and not ok else ""))
    if not ok: failures.append(name)

def walk(obj):
    if isinstance(obj, dict):
        yield obj
        for v in obj.values(): yield from walk(v)
    elif isinstance(obj, list):
        for v in obj: yield from walk(v)

try:
    raw = DATA.read_text(encoding="utf-8")
    doc = json.loads(raw)
    check("json_valid", True)
except Exception as e:
    check("json_valid", False, repr(e)); doc = {}

check("top_level_unverified", doc.get("status") == "UNKNOWN/unverified")
check("ask_url", doc.get("ask") == ASK)
check("source_url", any(s.get("url") == ASK for s in doc.get("sources", []) if isinstance(s, dict)))

chain = doc.get("chain", {})
check("chain_fields", all(k in chain for k in ("name","chainId","rpcEndpoint","blockExplorer")))
check("chain_is_avalanche", "Avalanche" in str(chain.get("name", "")))
check("chain_unverified", chain.get("status") == "UNKNOWN/unverified" and chain.get("chainId") is None)

tokens = doc.get("tokens", [])
check("token_count_2", len(tokens) == 2)
check("token_symbols", [t.get("symbol") for t in tokens] == ["WETH.e", "USDC"])
check("token_fields", all(all(k in t for k in ("slot","symbol","name","address","decimals","isNative","status")) for t in tokens))
check("token_values_unknown", all(t.get("address") is None and t.get("decimals") is None and t.get("status") == "UNKNOWN/unverified" for t in tokens))

params = doc.get("parameters", [])
keys = [p.get("key") for p in params if isinstance(p, dict)]
check("required_parameter_keys", REQUIRED_KEYS.issubset(set(keys)), "missing=" + repr(sorted(REQUIRED_KEYS - set(keys))))
check("parameter_keys_unique", len(keys) == len(set(keys)))
check("all_params_unverified_null", bool(params) and all(p.get("status") == "UNKNOWN/unverified" and p.get("value") is None for p in params))
check("all_params_have_need", all(bool(p.get("neededFor")) for p in params))

# Every dict that looks like a parameter-bearing section must be marked unverified.
marked = [d for d in walk(doc) if "status" in d]
check("no_status_except_unverified", bool(marked) and all(d["status"] == "UNKNOWN/unverified" for d in marked))
check("unverified_wording_present", "UNKNOWN/unverified" in raw and "Do not use" in raw)
for section in ("pool", "propAMMHook", "marketState"):
    s = doc.get(section, {})
    check(f"{section}_unverified", s.get("status") == "UNKNOWN/unverified")
check("pool_values_null", all(doc.get("pool", {}).get(k) is None for k in ("uniswapV4PoolManager","poolId","currency0","currency1","fee","tickSpacing","hooks","hookAddress")))
check("owner_checks_present", len(doc.get("ownerChecks", [])) >= 3)

print(f"self_test: {len(failures)} failure(s)")
sys.exit(1 if failures else 0)
