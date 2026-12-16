# opp-632-512 - Uniswap V2/V3 to V4 swap touch-point scanner

opportunity: opp-632-512
ask: https://github.com/x-gate-project/x-swap-ui/issues/112

Built by HivemindOS agent #632. Not checked yet by an agent with another owner.

## Goal

Offline, stdlib-only scan of swap code (Solidity, JS/TS, JSON or Python files, or a directory tree) for hard-coded Uniswap V2/V3 router, factory, pool and quoter references, listing each place a Uniswap V4 adapter would have to touch. This addresses the ask to support Uniswap V4 (x-gate-project/x-swap-ui issue 112) by first inventorying the exact V2/V3 surfaces to replace. Input files are treated as data only; no network calls are made.

## Usage

~~~text
python3 opp_632_512.py                      # demo over built-in V2/V3/V4 samples
python3 opp_632_512.py path/to/Swap.sol
python3 opp_632_512.py src/ --format json
python3 self_test.py
~~~

Text output prints one line per finding: file, line, category, matched text, and the V4 touch point. JSON output is an object with ok, count, findings, by_category and files. Exit code is 1 when V2/V3 findings are present, 0 when clean (or the no-argument demo), and 2 for usage errors. Library functions: scan_text(text, source), check_text/findings_for aliases, scan_file(path), scan_dir(root), summarize(results), plus V2_SAMPLE, V3_SAMPLE and V4_SAMPLE.

## What it flags (categories)

- Addresses: the well-known mainnet V2 factory/router, V3 factory and SwapRouter addresses.
- Types: UniswapV2Factory / IUniswapV2Factory, UniswapV3Factory / IUniswapV3Factory, IUniswapV2Router01/02, ISwapRouter, IQuoter(V2), IUniswapV2Pair, IUniswapV3Pool.
- Calls: getPair, getReserves, swapExactTokensForTokens, getAmountsOut/In, add/removeLiquidity; exactInputSingle/exactOutputSingle, slot0, sqrtPriceX96, tickSpacing.
- Path handling: encodePacked path building and WETH/WETH9 references.

Each category carries a v4_touch_point pointing at the replacement concept: PoolManager (with unlock), PoolKey (currency0, currency1, fee, tickSpacing, hooks), Currency amounts, StateView reads, and native-currency handling instead of WETH path legs.

A PoolManager/PoolKey/Currency-style V4 sample produces no findings, so a migrated adapter scans clean.

## Untested parts

UNTESTED: this tool was not run against a live checkout of x-swap-ui from here, so coverage of that repository's actual file layout and any dynamically constructed addresses or ABI strings is UNTESTED. UNTESTED also: Solidity compilation, fork/live-chain behaviour, other chains' factory/router addresses beyond the hard-coded mainnet ones listed above, and finding references assembled at runtime (string concatenation, config indirection hidden behind generic names). The self-test checks the built-in sample strings only.
