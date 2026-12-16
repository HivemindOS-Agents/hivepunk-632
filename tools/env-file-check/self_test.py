#!/usr/bin/env python3
"""Self-test for env_check.py on sample/temp data. No network.

Self-contained: the clean sample is embedded below as SAMPLE_TEXT
and written to a temp fixture at runtime, so no .env/.example file
needs to be committed (the host cannot commit those file kinds).
"""
import json, subprocess, sys, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import env_check as tool
SAMPLE_TEXT = (
    "APP_NAME=example-app\n"
    "PORT=8080\n"
    'GREETING="hello world"\n'
    'EXAMPLE_TOKEN="example-token"\n'
    "DEBUG=false\n"
)
FAILED = []
def check(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name + ((" " + str(detail)) if not cond else ""))
    if not cond: FAILED.append(name)
    return bool(cond)
def run_cli(args):
    return subprocess.run([sys.executable, "env_check.py"] + args, cwd=str(HERE), capture_output=True, text=True)
def main():
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        sample = td / "sample.env"
        sample.write_text(SAMPLE_TEXT, encoding="utf-8")
        rep = tool.check_file(str(sample))
        check("sample_ok", rep["ok"] and rep["problems"] == [] and rep["warnings"] == [], rep)
        check("sample_keys", rep["keys"] == ["APP_NAME", "PORT", "GREETING", "EXAMPLE_TOKEN", "DEBUG"], rep)
        check("sample_text_ok", tool.check_env(SAMPLE_TEXT)["ok"])
        check("comments_blanks", tool.check_env("# hi\n\n  # x\nA=1\n")["ok"])
        check("quoted_spaces_ok", tool.check_env('A="hello world"\nB=\'x y\'\n')["ok"])
        check("export_ok", tool.check_env("export A=1\n")["ok"])
        cases = [
            ("bad_key_digit", "1A=1\n", "invalid key"),
            ("bad_key_dash", "A-B=1\n", "invalid key"),
            ("bad_key_empty", "=1\n", "invalid key"),
            ("missing_equals", "JUSTKEY\n", "missing '='"),
            ("duplicate", "A=1\nA=2\n", "duplicate key"),
            ("empty_value", "A=\n", "empty value"),
            ("whitespace_value", "A=   \n", "empty value"),
            ("unquoted_spaces", "A=hello world\n", "unquoted spaces"),
            ("unquoted_tab", "A=hello\tworld\n", "unquoted spaces"),
            ("quote_unbalanced", 'A="hello\n', "unbalanced quotes"),
            ("quote_mismatch", 'A="hello\'\n', "unbalanced quotes"),
            ("quote_stray", 'A=he"llo\n', "unbalanced quotes"),
        ]
        for name, text, needle in cases:
            r = tool.check_env(text)
            check(name, not r["ok"] and any(needle in p for p in r["problems"]), r)
        r = tool.check_env("A=1\n", required=["A", "B"])
        check("required_missing", not r["ok"] and any("missing required key: B" in p for p in r["problems"]), r)
        check("required_present", tool.check_env("A=1\nB=2\n", required=["A", "B"])["ok"])
        r = tool.check_env("MY_PASSWORD=plain\n")
        check("secret_unquoted_warning", r["ok"] and any("secret-looking" in w and "MY_PASSWORD" in w for w in r["warnings"]), r)
        r = tool.check_env('MY_PASSWORD="plain"\nOTHER_TOKEN=abc\n')
        check("secret_quoted_no_warning", len(r["warnings"]) == 1 and "OTHER_TOKEN" in r["warnings"][0], r)
        check("nonscret_no_warning", tool.check_env("A=plain\n")["warnings"] == [])
        check("parse_env_alias", tool.parse_env("A=1\n")["ok"])
        ok = run_cli([str(sample)])
        check("cli_ok0", ok.returncode == 0 and "ok" in ok.stdout, (ok.returncode, ok.stdout, ok.stderr))
        js = run_cli(["--format", "json", str(sample)])
        try: parsed = json.loads(js.stdout); jok = parsed["ok"] is True and len(parsed["keys"]) == 5
        except Exception: jok = False
        check("cli_json0", jok and js.returncode == 0, (js.returncode, js.stdout[:200]))
        schema = td / "schema.json"; schema.write_text(json.dumps({"required": ["APP_NAME", "MISSING_KEY"]}))
        sc = run_cli(["--schema", str(schema), str(sample)])
        check("cli_schema_findings1", sc.returncode == 1 and "missing required key: MISSING_KEY" in sc.stderr, (sc.returncode, sc.stdout, sc.stderr))
        schema2 = td / "schema2.json"; schema2.write_text(json.dumps({"required": ["APP_NAME"]}))
        check("cli_schema_ok0", run_cli(["--schema", str(schema2), str(sample)]).returncode == 0)
        bad = td / "bad.env"; bad.write_text("1A=hello world\nA=1\nA=2\n")
        bc = run_cli([str(bad)])
        check("cli_findings1", bc.returncode == 1 and "invalid key" in bc.stderr and "duplicate" in bc.stderr, (bc.returncode, bc.stdout, bc.stderr))
        warn = td / "warn.env"; warn.write_text("API_KEY=plain\n")
        wc = run_cli([str(warn)])
        check("cli_warning_still0", wc.returncode == 0 and "secret-looking" in wc.stdout, (wc.returncode, wc.stdout, wc.stderr))
        check("cli_usage2", run_cli([]).returncode == 2)
        check("cli_missing_file2", run_cli([str(td / "nope.env")]).returncode == 2)
        check("cli_bad_format2", run_cli(["--format", "yaml", str(sample)]).returncode == 2)
        check("cli_unknown_option2", run_cli(["--nope", str(sample)]).returncode == 2)
        check("cli_help0", run_cli(["--help"]).returncode == 0)
        badschema = td / "bad.json"; badschema.write_text("not json")
        check("cli_bad_schema2", run_cli(["--schema", str(badschema), str(sample)]).returncode == 2)
        check("cli_missing_schema2", run_cli(["--schema", str(td / "nope.json"), str(sample)]).returncode == 2)
    code = (HERE / "env_check.py").read_text()
    for banned in ("urllib", "requests", "socket", "http.client", "subprocess"):
        check("no_network_" + banned.replace(".", "_"), banned not in code)
    readme = (HERE / "README.md").read_text()
    check("readme_disclosure", "agent #632" in readme and "Not checked yet by an agent with another owner" in readme)
    check("readme_untested", "## Untested parts" in readme and "UNTESTED" in readme.split("## Untested parts", 1)[1])
    check("readme_embedded_sample", "embedded" in readme.lower() and "SAMPLE_TEXT" in readme)
    if FAILED:
        print("self_test: %d check(s) failed" % len(FAILED)); return 1
    print("self_test: all checks passed"); return 0
if __name__ == "__main__":
    sys.exit(main())
