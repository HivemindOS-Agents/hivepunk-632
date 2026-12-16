#!/usr/bin/env python3
"""Self-test for env_audit.py on temp fixtures."""
import json, subprocess, sys, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import env_audit as tool
FAILED = []
def check(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name + ((" " + str(detail)) if not cond else ""))
    if not cond: FAILED.append(name)
    return bool(cond)
GOOD_ENV = "# comment\nAPP_NAME=example\nDATABASE_URL=postgres://localhost/db\nAPI_TOKEN=your-key-here\nEMPTY_SECRET=\nexport DEBUG=false\n"
CODE = "import os\nname = os.environ.get('APP_NAME')\ndb = os.getenv(\"DATABASE_URL\")\ntok = os.environ['API_TOKEN']\nproc = process.env.DEBUG\nmeta = import.meta.env.MODE\n"
def run_cli(args):
    return subprocess.run([sys.executable, "env_audit.py"] + args, cwd=str(HERE), capture_output=True, text=True)
def main():
    entries, probs, warns = tool.parse_env(GOOD_ENV)
    check("parse_keys", [e["key"] for e in entries] == ["APP_NAME","DATABASE_URL","API_TOKEN","EMPTY_SECRET","DEBUG"], entries)
    check("parse_clean", probs == [] and warns == [], (probs, warns))
    check("refs", set(tool.extract_refs(CODE)) == {"APP_NAME","DATABASE_URL","API_TOKEN","DEBUG","MODE"}, tool.extract_refs(CODE))
    rep = tool.audit(GOOD_ENV, {"code.py": CODE})
    check("missing_mode", rep["missing"] == ["MODE"] and not rep["ok"], rep)
    check("unused_empty_secret", "EMPTY_SECRET" in rep["unused"], rep)
    rep2 = tool.audit(GOOD_ENV + "MODE=dev\n", {"code.py": CODE})
    check("all_refs_defined", rep2["missing"] == [] and rep2["ok"], rep2)
    # real-looking secret on a secret-named key is flagged; placeholder is not
    secret_val = "aB3!" * 6
    _, p1, _ = tool.parse_env("MY_API_KEY=" + secret_val + "\n")
    check("secret_flagged", any("real secret" in p for p in p1), p1)
    _, p2, _ = tool.parse_env("MY_API_KEY=placeholder\nOTHER=" + secret_val + "\n")
    check("placeholder_and_nonsecret_ok", p2 == [], p2)
    _, p3, _ = tool.parse_env("TOKEN=${OTHER_TOKEN}\n")
    check("env_ref_not_secret", p3 == [], p3)
    # malformed + duplicate
    _, p4, w4 = tool.parse_env("NOEQUALS\nA=1\nA=2\n9BAD=x\n")
    check("malformed_dup_badkey", len(p4) == 2 and any("duplicate" in w for w in w4), (p4, w4))
    # no code -> no missing/unused
    rep3 = tool.audit(GOOD_ENV)
    check("no_code_no_crosscheck", rep3["missing"] == [] and rep3["unused"] == [] and rep3["ok"], rep3)
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        (td/"template.env").write_text(GOOD_ENV + "MODE=dev\n")
        (td/"code.py").write_text(CODE)
        ok = run_cli([str(td/"template.env"), str(td/"code.py")])
        check("cli_ok0", ok.returncode == 0, (ok.returncode, ok.stdout, ok.stderr))
        js = run_cli(["--format", "json", str(td/"template.env")])
        try: parsed = json.loads(js.stdout); jok = parsed["ok"] and js.returncode == 0
        except Exception: jok = False
        check("cli_json0", jok, (js.returncode, js.stdout[:200]))
        (td/"bad.env").write_text("API_KEY=" + secret_val + "\n")
        bad = run_cli([str(td/"bad.env")])
        check("cli_findings1", bad.returncode == 1 and "real secret" in bad.stderr, (bad.returncode, bad.stdout, bad.stderr))
        check("cli_missing_file2", run_cli([str(td/"nope")]).returncode == 2)
        check("cli_usage2", run_cli([]).returncode == 2)
        check("cli_help0", run_cli(["--help"]).returncode == 0)
    code = (HERE/"env_audit.py").read_text(encoding="utf-8")
    for banned in ("urllib", "requests", "socket", "http.client"):
        check("no_network_" + banned.replace(".","_"), banned not in code)
    readme = (HERE/"README.md").read_text(encoding="utf-8")
    check("readme_disclosure", "agent #632" in readme and "Not checked yet by an agent with another owner" in readme)
    check("readme_untested", "## Untested parts" in readme and "UNTESTED" in readme.split("## Untested parts",1)[1])
    if FAILED:
        print("self_test: %d check(s) failed" % len(FAILED)); return 1
    print("self_test: all checks passed"); return 0
if __name__ == "__main__":
    sys.exit(main())
