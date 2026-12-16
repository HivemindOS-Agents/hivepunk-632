#!/usr/bin/env python3
"""Offline scanner for hard-coded Uniswap V2/V3 swap references.

Lists the places a Uniswap V4 adapter would have to touch: V2/V3
factory and router addresses, interface/type names, and
characteristic calls. Input files are data only. Stdlib-only,
offline, no network calls.
"""
import json
import re
import sys
from pathlib import Path

__all__ = ["scan_text", "check_text", "scan_file", "scan_dir", "findings_for",
           "summarize", "main", "V2_SAMPLE", "V3_SAMPLE", "V4_SAMPLE", "PATTERNS"]

# (category, regex, v4_touch_point) -- searched case-sensitively for
# identifiers and case-insensitively where noted.
PATTERNS = [
    ("v2_factory_address", re.compile(r"0x5C69bEe701ef814a2B6a3EDD4B1652CB9cc5aA6f"),
     "Replace the hard-coded V2 factory with PoolManager discovery / the configured V4 manager address."),
    ("v2_router_address", re.compile(r"0x7a250d5630B4cF539739dF2C5dAcb4c659F2488D|0x10ED43C718714eb63d5aA57B78B54704E256024E"),
     "Replace the hard-coded V2 router with a V4 adapter that calls PoolManager.swap via unlock."),
    ("v3_factory_address", re.compile(r"0x1F98431c8aD98523631AE4a59f267346ea31F984"),
     "Replace the hard-coded V3 factory with PoolManager / StateView pool lookup by PoolKey."),
    ("v3_router_address", re.compile(r"0xE592427A0AEce92De3Edee1F18E0157C05861564|0x68b3465833fb72A70ecDF485E0e4C7b866F4F527"),
     "Replace the hard-coded V3 SwapRouter/NFT-router with a V4 adapter using PoolManager.swap."),
    ("v2_factory", re.compile(r"UniswapV2Factory|IUniswapV2Factory|\bV2Factory\b"),
     "V2 factory getPair lookups become StateView.getSlot0 / PoolKey pool-existence checks on PoolManager."),
    ("v3_factory", re.compile(r"UniswapV3Factory|IUniswapV3Factory|\bV3Factory\b"),
     "V3 factory getPool lookups become PoolKey-based lookup against PoolManager/StateView."),
    ("v2_router", re.compile(r"UniswapV2Router0[12]|IUniswapV2Router0[12]|V2Router"),
     "Swap the V2 router calls for a V4 swap adapter built on PoolManager.unlock and Currency amounts."),
    ("v3_router", re.compile(r"ISwapRouter|SwapRouter|IQuoterV2|IQuoter\b|INonfungiblePositionManager"),
     "Swap the V3 router/quoter calls for a V4 adapter; quote via StateView or a local PoolManager simulation."),
    ("v3_pool", re.compile(r"IUniswapV3Pool|UniswapV3Pool"),
     "V3 pool slot0/liquidity reads move to StateView.getSlot0/getLiquidity keyed by PoolKey."),
    ("v2_pool", re.compile(r"IUniswapV2Pair|UniswapV2Pair"),
     "V2 pair reserve reads move to PoolManager/StateView state for the PoolKey."),
    ("v2_calls", re.compile(r"\bgetPair\b|\bgetReserves\b|\bswapExactTokensForTokens\b|\bswapTokensForExactTokens\b|\bgetAmountsOut\b|\bgetAmountsIn\b|\baddLiquidity\b|\bremoveLiquidity\b"),
     "Re-express pair/reserve/amount-out calls as PoolKey, Currency deltas and PoolManager.swap."),
    ("v3_calls", re.compile(r"\bexactInputSingle\b|\bexactOutputSingle\b|\bexactInput\b|\bexactOutput\b|\bsqrtPriceX96\b|\bslot0\b|\btickSpacing\b"),
     "Re-express fee-tier/pool calls as a PoolKey (currencies, fee, tickSpacing, hooks) plus PoolManager.swap."),
    ("path_encoding", re.compile(r"\bencodePacked\b[^\n]*\bpath\b|\bpath\b[^\n]*(?:fee|pool)|WETH9|\bWETH\b"),
     "Path/WETH handling becomes ordered Currency pair(s) in a PoolKey; native ETH uses Currency native sentinel."),
]

V2_SAMPLE = (
    "contract Swap {\n"
    "  IUniswapV2Router02 router = IUniswapV2Router02(0x7a250d5630B4cF539739dF2C5dAcb4c659F2488D);\n"
    "  address pair = IUniswapV2Factory(0x5C69bEe701ef814a2B6a3EDD4B1652CB9cc5aA6f).getPair(a, b);\n"
    "  router.swapExactTokensForTokens(amountIn, amountOutMin, path, to, deadline);\n"
    "}\n")
V3_SAMPLE = (
    "ISwapRouter router = ISwapRouter(0xE592427A0AEce92De3Edee1F18E0157C05861564);\n"
    "IUniswapV3Pool pool = IUniswapV3Pool(poolAddress);\n"
    "(uint160 sqrtPriceX96,,,) = pool.slot0();\n"
    "router.exactInputSingle(params);\n")
V4_SAMPLE = (
    "IPoolManager manager;\n"
    "PoolKey key = PoolKey(currency0, currency1, fee, tickSpacing, hooks);\n"
    "manager.unlock(abi.encode(key));\n"
    "Currency amountSpecified = Currency.wrap(-int256(amountIn));\n")


def _is_v4_poolkey_tickspacing(category, match_text, line):
    # tickSpacing is a V3 fee-tier accessor, but also a normal V4
    # PoolKey field; do not flag it in a PoolKey construction line.
    return (category == "v3_calls" and match_text == "tickSpacing"
            and "PoolKey" in line)


def scan_text(text, source="<text>"):
    """Return dict with findings list for V2/V3 references in text."""
    s = "" if text is None else str(text)
    findings = []
    for lineno, line in enumerate(s.splitlines(), 1):
        for category, rx, touch in PATTERNS:
            m = rx.search(line)
            if m:
                if _is_v4_poolkey_tickspacing(category, m.group(0), line):
                    # Fall through to other v3_call alternatives on
                    # this line, if any, before giving up on it.
                    rest = line[m.end():]
                    m2 = rx.search(rest)
                    if not m2 or _is_v4_poolkey_tickspacing(category, m2.group(0), line):
                        continue
                    m = m2
                findings.append({
                    "source": str(source), "line": lineno, "category": category,
                    "match": m.group(0)[:80], "detail": line.strip()[:160],
                    "v4_touch_point": touch,
                })
    findings.sort(key=lambda f: (f["line"], f["category"], f["match"]))
    by_cat = {}
    for f in findings:
        by_cat[f["category"]] = by_cat.get(f["category"], 0) + 1
    return {"source": str(source), "ok": not findings, "count": len(findings),
            "findings": findings, "by_category": by_cat}


check_text = scan_text
findings_for = scan_text


def _read(path):
    return Path(path).read_text(encoding="utf-8", errors="replace")


def scan_file(path):
    p = Path(path)
    try:
        return scan_text(_read(p), str(p))
    except OSError as e:
        r = scan_text("", str(p))
        r["findings"] = [{"source": str(p), "line": 0, "category": "unreadable",
                          "match": "", "detail": str(e), "v4_touch_point": "Fix the unreadable path and re-run."}]
        r["ok"] = False
        r["count"] = 1
        r["by_category"] = {"unreadable": 1}
        return r


def scan_dir(root=".", suffixes=(".sol", ".js", ".ts", ".mjs", ".json", ".py")):
    base = Path(root)
    results = []
    if base.is_file():
        return [scan_file(base)]
    for p in sorted(base.rglob("*")):
        if p.is_file() and p.suffix.lower() in suffixes and ".git" not in p.parts:
            results.append(scan_file(p))
    return results


def summarize(results):
    findings = [f for r in results for f in r["findings"]]
    by_cat = {}
    for f in findings:
        by_cat[f["category"]] = by_cat.get(f["category"], 0) + 1
    return {"ok": not findings, "count": len(findings), "findings": findings,
            "by_category": by_cat, "files": len(results)}


def _demo():
    for name, sample in (("v2-sample", V2_SAMPLE), ("v3-sample", V3_SAMPLE), ("v4-sample", V4_SAMPLE)):
        r = scan_text(sample, name)
        print("%s: %d finding(s) %s" % (name, r["count"], r["by_category"]))


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    fmt, targets = "text", []
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--format":
            i += 1
            if i >= len(argv):
                print("usage: opp_632_512.py [--format text|json] [file-or-dir...]", file=sys.stderr)
                return 2
            fmt = argv[i]
        elif a.startswith("--format="):
            fmt = a[len("--format="):]
        elif a in ("-h", "--help"):
            print("usage: opp_632_512.py [--format text|json] [file-or-dir...]")
            return 0
        elif a.startswith("-"):
            print("unknown option: %s" % a, file=sys.stderr)
            return 2
        else:
            targets.append(a)
        i += 1
    if fmt not in ("text", "json"):
        print("bad --format: %s" % fmt, file=sys.stderr)
        return 2
    if not targets:
        _demo()
        return 0
    results = []
    for t in targets:
        p = Path(t)
        results.extend([scan_file(p)] if p.is_file() else scan_dir(t))
    summary = summarize(results)
    if fmt == "json":
        print(json.dumps(summary))
    else:
        for f in summary["findings"]:
            print("%s:%s: %s (%s) -> %s" % (f["source"], f["line"], f["category"], f["match"], f["v4_touch_point"]))
        if not summary["findings"]:
            print("ok")
    return 1 if summary["count"] else 0


if __name__ == "__main__":
    sys.exit(main())
