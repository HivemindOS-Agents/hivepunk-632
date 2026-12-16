#!/usr/bin/env python3
"""Self-test for bracket_balance.py on inline/temp data. No network."""
import json, subprocess, sys, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bracket_balance as tool
SAMPLE_TEXT = 'values = [1, 2, {"a": (3)}]\nlabel = "(not a bracket)"\n# a comment with ] ignored\n'
FAILED = []
def check(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name + ((" " + str(detail)) if not cond else ""))
    if not cond: FAILED.append(name)
    return bool(cond)
def run_cli(args):
    return subprocess.run([sys.executable, "bracket_balance.py"] + args, cwd=str(HERE), capture_output=True, text=True)
def main():
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        sample = td / "sample.txt"
        sample.write_text(SAMPLE_TEXT, encoding="utf-8")
        rep = tool.check_file(str(sample))
        check("sample_ok", rep["ok"] and rep["problems"] == [] and rep["warnings"] == [], rep)
        check("sample_pairs", rep["pairs"] == 3 and rep["stats"] == {"()": 1, "[]": 1, "{}": 1}, rep)
        check("sample_depth", rep["max_depth"] == 3, rep)
        check("empty_ok", tool.check_text("")["ok"])
        check("plain_ok", tool.check_text("no brackets\n")["ok"])
        check("nested_ok", tool.check_text("({[]})\n")["ok"])
        check("string_ignored", tool.check_text('s = ")][{"\n')["ok"])
        check("single_quote_ignored", tool.check_text("s = '([\n")["ok"])
        check("escaped_quote", tool.check_text('s = "a\\" ) " ( \n')["ok"])
        check("comment_ignored", tool.check_text("# ) ] }\n()\n")["ok"])
        r = tool.check_text("foo(\n")
        check("unclosed", not r["ok"] and any("unclosed" in p and "line 1" in p for p in r["problems"]), r)
        r = tool.check_text("foo)\n")
        check("unmatched", not r["ok"] and any("unmatched closer" in p for p in r["problems"]), r)
        r = tool.check_text("([)]\n")
        check("mismatched", not r["ok"] and any("mismatched" in p for p in r["problems"]), r)
        r = tool.check_text("[\n(\n")
        check("multi_unclosed", not r["ok"] and r["unclosed"] == 2, r)
        check("parse_alias", tool.parse_brackets("()\n")["ok"])
        ok = run_cli([str(sample)])
        check("cli_ok0", ok.returncode == 0 and "ok" in ok.stdout, (ok.returncode, ok.stdout, ok.stderr))
        js = run_cli(["--format", "json", str(sample)])
        try: parsed = json.loads(js.stdout); jok = parsed["ok"] is True and parsed["files"][0]["pairs"] == 3
        except Exception: jok = False
        check("cli_json0", jok and js.returncode == 0, (js.returncode, js.stdout[:200]))
        bad = td / "bad.txt"; bad.write_text("([)]\n")
        bc = run_cli([str(bad)])
        check("cli_bad1", bc.returncode == 1 and "mismatched" in bc.stderr, (bc.returncode, bc.stdout, bc.stderr))
        check("cli_usage2", run_cli([]).returncode == 2)
        check("cli_missing2", run_cli([str(td / "nope.txt")]).returncode == 2)
        check("cli_bad_format2", run_cli(["--format", "yaml", str(sample)]).returncode == 2)
        check("cli_unknown2", run_cli(["--nope", str(sample)]).returncode == 2)
        check("cli_help0", run_cli(["--help"]).returncode == 0)
    code = (HERE / "bracket_balance.py").read_text()
    for banned in ("urllib", "requests", "socket", "http.client", "subprocess"):
        check("no_network_" + banned.replace(".", "_"), banned not in code)
    readme = (HERE / "README.md").read_text()
    check("readme_disclosure", "agent #632" in readme and "Not checked yet by an agent with another owner" in readme)
    check("readme_untested", "## Untested parts" in readme and "UNTESTED" in readme.split("## Untested parts", 1)[1])
    check("readme_embedded", "embedded" in readme.lower())
    if FAILED:
        print("self_test: %d check(s) failed" % len(FAILED)); return 1
    print("self_test: all checks passed"); return 0
if __name__ == "__main__":
    sys.exit(main())
