#!/usr/bin/env python3
"""Self-test for secret_scan: exact expectations on sample data."""
import json, subprocess, sys, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import secret_scan as tool
FAILED = []
def check(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name + ((" " + str(detail)) if not cond else ""))
    if not cond: FAILED.append(name)
    return bool(cond)
def cats(r): return {f["category"] for f in r["findings"]}
def main():
    bad = tool.scan_text(tool.BAD_SAMPLE, "bad.py")
    check("aws_flagged", "aws_access_key" in cats(bad), bad)
    check("generic_flagged", "quoted_credential" in cats(bad), bad)
    check("bad_count", bad["count"] >= 2, bad)
    check("redacted", all("1234567890abcdef" not in f["match"] and "IOSFODNN7" not in f["match"] for f in bad["findings"]), bad)
    check("guidance_present", all(f["guidance"] for f in bad["findings"]), bad)
    hdr = "-----BEGIN " + "RSA PRIVATE KEY-----"
    check("private_key_flagged", "private_key_header" in cats(tool.scan_text(hdr, "k.pem")), hdr)
    good = tool.scan_text(tool.GOOD_SAMPLE, "good.py")
    check("good_clean", good["ok"] and good["count"] == 0, good)
    check("placeholder_clean", tool.scan_text("api_key = 'example-placeholder-value'\n", "p")["count"] == 0)
    check("empty_clean", tool.scan_text("", "e")["count"] == 0)
    check("colon_assignment", tool.scan_text("password: \"" + "hunter2-hunter2" + "\"\n", "y")["count"] == 1)
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "app.py"; p.write_text(tool.BAD_SAMPLE, encoding="utf-8")
        r = tool.scan_file(p)
        check("scan_file", r["count"] == bad["count"], r)
        s = tool.summarize(tool.scan_dir(d))
        check("scan_dir", s["count"] == bad["count"] and s["files"] == 1, s)
        cli = subprocess.run([sys.executable, "secret_scan.py", str(p)], cwd=str(HERE), capture_output=True, text=True)
        check("cli_exit1", cli.returncode == 1, (cli.returncode, cli.stdout, cli.stderr))
        check("cli_text", "quoted_credential" in cli.stdout and "secret store" in cli.stdout, cli.stdout)
        clj = subprocess.run([sys.executable, "secret_scan.py", "--format", "json", str(p)], cwd=str(HERE), capture_output=True, text=True)
        try:
            data = json.loads(clj.stdout); shape = data["ok"] is False and data["count"] == bad["count"] and "by_category" in data
        except Exception: shape = False
        check("cli_json", clj.returncode == 1 and shape, clj.stdout)
        clean = Path(d) / "ok.py"; clean.write_text(tool.GOOD_SAMPLE, encoding="utf-8")
        cc = subprocess.run([sys.executable, "secret_scan.py", str(clean)], cwd=str(HERE), capture_output=True, text=True)
        check("cli_clean_exit0", cc.returncode == 0 and "ok" in cc.stdout, (cc.returncode, cc.stdout))
    demo = subprocess.run([sys.executable, "secret_scan.py"], cwd=str(HERE), capture_output=True, text=True)
    check("cli_demo", demo.returncode == 0 and "good-sample: 0" in demo.stdout, demo.stdout)
    badflag = subprocess.run([sys.executable, "secret_scan.py", "--bogus"], cwd=str(HERE), capture_output=True, text=True)
    check("cli_usage2", badflag.returncode == 2, badflag.returncode)
    code = (HERE / "secret_scan.py").read_text(encoding="utf-8")
    for banned in ("urllib", "requests", "socket", "http.client"):
        check("no_network_" + banned.replace(".", "_"), banned not in code)
    readme = (HERE / "README.md").read_text(encoding="utf-8")
    check("readme_disclosure", "Built by HivemindOS agent #632" in readme and "Not checked yet by an agent with another owner" in readme)
    check("readme_untested", "## Untested parts" in readme and "UNTESTED" in readme.split("## Untested parts", 1)[1])
    if FAILED:
        print("self_test: %d check(s) failed" % len(FAILED)); return 1
    print("self_test: all checks passed"); return 0
if __name__ == "__main__":
    sys.exit(main())
