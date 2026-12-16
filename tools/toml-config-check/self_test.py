#!/usr/bin/env python3
"""Self-test for toml_check.py on sample/temp data. No network."""
import json, subprocess, sys, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import toml_check as tool
FAILED = []
def check(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name + ((" " + str(detail)) if not cond else ""))
    if not cond: FAILED.append(name)
    return bool(cond)
GOOD_SCHEMA = {"required": ["app.name", "app.port"], "types": {"app.port": "int", "app.debug": "bool", "app.name": "string", "limits.tags": "array", "limits.ratio": "float"}, "enums": {"app.mode": ["dev", "prod"]}, "ranges": {"app.port": [1, 65535]}, "allowed": ["app.name", "app.port", "app.mode", "app.debug", "limits.retries", "limits.ratio", "limits.tags"]}
def run_cli(args):
    return subprocess.run([sys.executable, "toml_check.py"] + args, cwd=str(HERE), capture_output=True, text=True)
def main():
    sample = HERE / "sample_config.toml"
    data = tool.load_toml(sample)
    check("parse_sample", data["app"]["name"] == "demo" and data["app"]["port"] == 8080, data)
    flat = tool.flatten(data)
    check("flatten", flat.get("app.mode") == "dev" and flat.get("limits.tags") == ["a", "b"] and "app" not in flat, flat)
    check("resolve", tool.resolve(data, "app.port") == (8080, True) and tool.resolve(data, "app.nope")[1] is False)
    check("good_clean", tool.check(data, GOOD_SCHEMA) == [], tool.check(data, GOOD_SCHEMA))
    bad = {"app": {"name": 1, "port": True, "mode": "stage", "debug": 0, "extra": 1}, "limits": {"retries": 3, "ratio": "x", "tags": "a"}}
    probs = tool.check(bad, GOOD_SCHEMA)
    check("bad_all_kinds", any("type mismatch app.name" in p for p in probs) and any("type mismatch app.port" in p for p in probs) and any("enum mismatch app.mode" in p for p in probs) and any("unknown key: app.extra" in p for p in probs), probs)
    probs2 = tool.check({"app": {"port": 70000}}, GOOD_SCHEMA)
    check("missing_and_range", any("missing required: app.name" in p for p in probs2) and any("out of range app.port" in p for p in probs2), probs2)
    check("no_allowed_no_unknown", tool.check(data, {"required": ["app.name"]}) == [])
    check("bad_schema_type", any("bad schema type" in p for p in tool.check(data, {"types": {"app.name": "widget"}})))
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        (td / "schema.json").write_text(json.dumps(GOOD_SCHEMA))
        ok = run_cli([str(sample), str(td / "schema.json")])
        check("cli_ok0", ok.returncode == 0 and "ok" in ok.stdout, (ok.returncode, ok.stdout, ok.stderr))
        js = run_cli(["--format", "json", str(sample), str(td / "schema.json")])
        try: parsed = json.loads(js.stdout); jok = parsed["ok"] is True and js.returncode == 0
        except Exception: jok = False
        check("cli_json0", jok, (js.returncode, js.stdout[:200]))
        (td / "bad.toml").write_text("app = {name = 1}\n")
        badc = run_cli([str(td / "bad.toml"), str(td / "schema.json")])
        check("cli_findings1", badc.returncode == 1 and "missing required" in badc.stderr, (badc.returncode, badc.stdout, badc.stderr))
        (td / "broken.toml").write_text("[app\n")
        check("cli_parse2", run_cli([str(td / "broken.toml"), str(td / "schema.json")]).returncode == 2)
        check("cli_missing_file2", run_cli([str(td / "nope.toml"), str(td / "schema.json")]).returncode == 2)
        check("cli_usage2", run_cli([str(sample)]).returncode == 2)
        check("cli_help0", run_cli(["--help"]).returncode == 0)
    code = (HERE / "toml_check.py").read_text()
    for banned in ("urllib", "requests", "socket", "http.client", "subprocess"):
        check("no_network_" + banned.replace(".", "_"), banned not in code)
    readme = (HERE / "README.md").read_text()
    check("readme_disclosure", "agent #632" in readme and "Not checked yet by an agent with another owner" in readme)
    check("readme_untested", "## Untested parts" in readme and "UNTESTED" in readme.split("## Untested parts", 1)[1])
    if FAILED:
        print("self_test: %d check(s) failed" % len(FAILED)); return 1
    print("self_test: all checks passed"); return 0
if __name__ == "__main__":
    sys.exit(main())
