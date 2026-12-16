#!/usr/bin/env python3
"""Self-test for csv_check.py on sample/temp data. No network."""
import json, subprocess, sys, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import csv_check as tool
FAILED = []
def check(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name + ((" " + str(detail)) if not cond else ""))
    if not cond: FAILED.append(name)
    return bool(cond)
def run_cli(args):
    return subprocess.run([sys.executable, "csv_check.py"] + args, cwd=str(HERE), capture_output=True, text=True)
SCHEMA = {"required": ["name", "age", "score", "active", "code"], "types": {"name": "string", "age": "int", "score": "float", "active": "bool"}, "enums": {"name": ["ada", "bob", "cy"]}, "ranges": {"age": [0, 120], "score": [0, 10]}, "regex": {"code": r"[A-Z]{2}-[0-9]{3}"}, "allow_extra": False}
def write(tmp, name, text):
    p = Path(tmp) / name; p.write_text(text, encoding="utf-8"); return p
def main():
    with tempfile.TemporaryDirectory() as td:
        sp = write(td, "schema.json", json.dumps(SCHEMA))
        rep = tool.check_csv(str(HERE / "sample.csv"), SCHEMA)
        check("sample_ok", rep["ok"] and rep["problems"] == [] and rep["rows"] == 3, rep)
        check("header_ok", tool.check_header(["name", "age", "score", "active", "code"], SCHEMA) == [])
        check("header_missing", any("missing required column" in p for p in tool.check_header(["name"], SCHEMA)))
        check("header_extra", any("extra column" in p for p in tool.check_header(["name", "age", "score", "active", "code", "zzz"], SCHEMA)))
        check("header_extra_allowed", tool.check_header(["name", "age", "score", "active", "code", "zzz"], dict(SCHEMA, allow_extra=True)) == [])
        check("header_duplicate", any("duplicate column" in p for p in tool.check_header(["name", "name"], SCHEMA)))
        check("header_empty", tool.check_header(None, SCHEMA) == ["empty CSV: no header row"])
        cases = [
            ("int_bad", "ada,thirty,9.5,true,AB-123\n", "is not a int"),
            ("float_bad", "ada,36,hi,true,AB-123\n", "is not a float"),
            ("bool_bad", "ada,36,9.5,maybe,AB-123\n", "is not a bool"),
            ("bool_as_int", "ada,36,9.5,2,AB-123\n", "is not a bool"),
            ("float_int_ok", "ada,36,9,true,AB-123\n", None),
            ("enum_bad", "zed,36,9.5,true,AB-123\n", "not in enum"),
            ("range_low", "ada,-1,9.5,true,AB-123\n", "out of range"),
            ("range_high", "ada,36,99,true,AB-123\n", "out of range"),
            ("regex_bad", "ada,36,9.5,true,ab123\n", "does not match regex"),
            ("empty_typed", "ada,,9.5,true,AB-123\n", "empty value fails type"),
            ("field_count", "ada,36,9.5,true\n", "expected 5 fields got 4"),
        ]
        header_line = "name,age,score,active,code\n"
        for name, body, needle in cases:
            p = write(td, name + ".csv", header_line + body)
            r = tool.check_csv(str(p), SCHEMA)
            if needle is None:
                check(name, r["ok"], r)
            else:
                check(name, not r["ok"] and any(needle in x for x in r["problems"]), r)
        check("rows_direct", tool.check_rows(["age"], [["x"]], {"types": {"age": "int"}}) != [])
        # CLI
        ok = run_cli([str(HERE / "sample.csv"), str(sp)])
        check("cli_ok0", ok.returncode == 0 and "ok" in ok.stdout, (ok.returncode, ok.stdout, ok.stderr))
        js = run_cli(["--format", "json", str(HERE / "sample.csv"), str(sp)])
        try: parsed = json.loads(js.stdout); jok = parsed["ok"] is True and parsed["rows"] == 3
        except Exception: jok = False
        check("cli_json0", jok and js.returncode == 0, (js.returncode, js.stdout[:200]))
        bad = write(td, "bad.csv", header_line + "ada,thirty,9.5,true,AB-123\n")
        bc = run_cli([str(bad), str(sp)])
        check("cli_findings1", bc.returncode == 1 and "is not a int" in bc.stderr, (bc.returncode, bc.stdout, bc.stderr))
        check("cli_usage2", run_cli([str(HERE / "sample.csv")]).returncode == 2)
        check("cli_missing2", run_cli([str(Path(td) / "nope.csv"), str(sp)]).returncode == 2)
        check("cli_bad_format2", run_cli(["--format", "yaml", str(HERE / "sample.csv"), str(sp)]).returncode == 2)
        check("cli_help0", run_cli(["--help"]).returncode == 0)
        badschema = write(td, "bad.json", "not json")
        check("cli_bad_schema2", run_cli([str(HERE / "sample.csv"), str(badschema)]).returncode == 2)
    code = (HERE / "csv_check.py").read_text()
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
