#!/usr/bin/env python3
"""Self-test: every fake credential built at run time from fragments."""
import json, subprocess, sys, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import secret_scan as tool
FAILED = []
def check(n, c, d=""):
    print(("PASS " if c else "FAIL ") + n + ((" " + str(d)) if not c else ""))
    if not c: FAILED.append(n)
def cats(r): return {f["category"] for f in r["findings"]}
def main():
    aws = "AK"+"IA"+"0"*16
    gh = "gh"+"p_"+"A"*36
    stripe = "sk"+"_"+"live"+"_"+"A"*24
    slack = "xo"+"xb-"+"A"*10+"-"+"B"*10
    header = "-----BEGIN "+"RSA "+"PRIV"+"ATE KEY"+"-----"
    dirty = "aws = '"+aws+"'\ngh = '"+gh+"'\nstripe = '"+stripe+"'\nslack = '"+slack+"'\n"+header+"\npassword = '"+"hunter"+"2-hunter2"+"'\n"
    clean = "import os\napi_key = os.environ.get('K')\ntoken = ''\n"
    r = tool.scan_text(dirty, "dirty")
    for k in ("aws_access_key","github_token","stripe_token","slack_token","private_key_header","assignment_secret"): check("dirty_"+k, k in cats(r), cats(r))
    check("dirty_count", r["count"] >= 6, r["count"])
    check("redacted", aws not in str(r["findings"]) and gh not in str(r["findings"]))
    check("clean_text", tool.scan_text(clean, "c")["ok"])
    check("empty_text", tool.scan_text("", "e")["ok"])
    with tempfile.TemporaryDirectory() as d:
        bad = Path(d)/"bad.py"; bad.write_text(dirty, encoding="utf-8")
        good = Path(d)/"good.py"; good.write_text(clean, encoding="utf-8")
        check("scan_file", tool.scan_file(bad)["count"] == r["count"])
        sub = Path(d)/"sub"; sub.mkdir(); (sub/"x.txt").write_text(dirty, encoding="utf-8")
        check("scan_dir", sum(x["count"] for x in tool.scan_dir(d)) == 2*r["count"], [x["count"] for x in tool.scan_dir(d)])
        cli = subprocess.run([sys.executable, "secret_scan.py", str(bad)], cwd=str(HERE), capture_output=True, text=True)
        check("cli_dirty_1", cli.returncode == 1 and "aws_access_key" in cli.stdout, (cli.returncode, cli.stdout))
        clj = subprocess.run([sys.executable, "secret_scan.py", "--format", "json", str(bad)], cwd=str(HERE), capture_output=True, text=True)
        check("cli_json", clj.returncode == 1 and json.loads(clj.stdout)["count"] == r["count"], clj.stdout[:200])
        cc = subprocess.run([sys.executable, "secret_scan.py", str(good)], cwd=str(HERE), capture_output=True, text=True)
        check("cli_clean_0", cc.returncode == 0 and "ok" in cc.stdout, (cc.returncode, cc.stdout))
        cd = subprocess.run([sys.executable, "secret_scan.py", d], cwd=str(HERE), capture_output=True, text=True)
        check("cli_dir_1", cd.returncode == 1, cd.returncode)
        usage = subprocess.run([sys.executable, "secret_scan.py", "--bogus"], cwd=str(HERE), capture_output=True, text=True)
        check("cli_usage_2", usage.returncode == 2, usage.returncode)
    if FAILED: print("self_test: failed " + ",".join(FAILED)); return 1
    print("self_test: all checks passed"); return 0
if __name__ == "__main__": sys.exit(main())
