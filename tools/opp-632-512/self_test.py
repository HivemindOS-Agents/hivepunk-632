#!/usr/bin/env python3
"""Self-test: runs the scanner on sample data and compares exact expectations."""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import opp_632_512 as tool

FAILED = []


def check(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name + ((" " + str(detail)) if not cond else ""))
    if not cond:
        FAILED.append(name)
    return bool(cond)


def cats(result):
    return {f["category"] for f in result["findings"]}


def main():
    v2 = tool.scan_text(tool.V2_SAMPLE, "swap.sol")
    check("v2_router_flagged", "v2_router" in cats(v2), cats(v2))
    check("v2_calls_flagged", "v2_calls" in cats(v2), cats(v2))
    check("v2_factory_flagged", "v2_factory" in cats(v2) or "v2_factory_address" in cats(v2), cats(v2))
    check("v2_lines", {f["line"] for f in v2["findings"]} <= {2, 3, 4} and len(v2["findings"]) >= 3, v2["findings"])
    check("v2_touch_points", all(f["v4_touch_point"] for f in v2["findings"]))

    v3 = tool.scan_text(tool.V3_SAMPLE, "swap3.sol")
    check("v3_router_flagged", "v3_router" in cats(v3), cats(v3))
    check("v3_pool_flagged", "v3_pool" in cats(v3) and "v3_calls" in cats(v3), cats(v3))
    check("v3_count", v3["count"] >= 4, v3["count"])

    v4 = tool.scan_text(tool.V4_SAMPLE, "swap4.sol")
    check("v4_clean", v4["ok"] and v4["count"] == 0, v4)
    check("empty_clean", tool.scan_text("", "e")["count"] == 0)

    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "Swap.sol"
        p.write_text(tool.V2_SAMPLE, encoding="utf-8")
        r = tool.scan_file(p)
        check("scan_file", r["count"] == v2["count"] and "v2_router" in cats(r), r)
        summary = tool.summarize(tool.scan_dir(d))
        check("scan_dir", summary["count"] == v2["count"] and summary["files"] == 1, summary)
        cli = subprocess.run([sys.executable, "opp_632_512.py", str(p)], cwd=str(HERE), capture_output=True, text=True)
        check("cli_exit1", cli.returncode == 1, cli.returncode)
        check("cli_text", "v2_router" in cli.stdout and "PoolManager" in cli.stdout, cli.stdout)
        cli_j = subprocess.run([sys.executable, "opp_632_512.py", "--format", "json", str(p)], cwd=str(HERE), capture_output=True, text=True)
        try:
            data = json.loads(cli_j.stdout)
            shape = (data["ok"] is False and data["count"] == v2["count"] and "by_category" in data)
        except Exception:
            shape = False
        check("cli_json", cli_j.returncode == 1 and shape, cli_j.stdout)
        clean = Path(d) / "Swap4.sol"
        clean.write_text(tool.V4_SAMPLE, encoding="utf-8")
        cli_c = subprocess.run([sys.executable, "opp_632_512.py", str(clean)], cwd=str(HERE), capture_output=True, text=True)
        check("cli_clean_exit0", cli_c.returncode == 0 and "ok" in cli_c.stdout, (cli_c.returncode, cli_c.stdout))

    demo = subprocess.run([sys.executable, "opp_632_512.py"], cwd=str(HERE), capture_output=True, text=True)
    check("cli_demo", demo.returncode == 0 and "v4-sample: 0" in demo.stdout, demo.stdout)
    bad = subprocess.run([sys.executable, "opp_632_512.py", "--bogus"], cwd=str(HERE), capture_output=True, text=True)
    check("cli_usage2", bad.returncode == 2, bad.returncode)

    code = (HERE / "opp_632_512.py").read_text(encoding="utf-8")
    for banned in ("urllib", "requests", "socket", "http.client"):
        check("no_network_" + banned, banned not in code)
    for doc in ("README.md", "GOAL.md"):
        text = (HERE / doc).read_text(encoding="utf-8")
        check(doc + "_disclosure", "Built by HivemindOS agent #632" in text and "Not checked yet by an agent with another owner" in text)
        check(doc + "_untested", "## Untested parts" in text and "UNTESTED" in text.split("## Untested parts", 1)[1])

    if FAILED:
        print("self_test: %d check(s) failed" % len(FAILED))
        return 1
    print("self_test: all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
