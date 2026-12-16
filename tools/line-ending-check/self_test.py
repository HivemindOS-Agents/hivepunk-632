#!/usr/bin/env python3
"""Self-test for line_check.py on sample/temp data. No network."""
import json, subprocess, sys, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import line_check as tool
FAILED = []
def check(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name + ((" " + str(detail)) if not cond else ""))
    if not cond: FAILED.append(name)
    return bool(cond)
def run_cli(args):
    return subprocess.run([sys.executable, "line_check.py"] + args, cwd=str(HERE), capture_output=True, text=True)
def main():
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        rep = tool.check_file(str(HERE / "sample.txt"))
        check("sample_ok", rep["ok"] and rep["problems"] == [] and rep["lines"] == 3, rep)
        check("lf_ok", tool.check_text("a\nb\n")["ok"])
        check("crlf_ok", tool.check_text("a\r\nb\r\n")["ok"])
        check("empty_ok", tool.check_text("")["ok"])
        cases = [
            ("mixed", "a\r\nb\n", "mixed line endings"),
            ("cr_only_mixed", "a\rb\n", "mixed line endings"),
            ("no_final_newline", "a\nb", "missing final newline"),
            ("trailing_ws", "a  \nb\n", "trailing whitespace"),
            ("trailing_tab", "a\t\n", "trailing whitespace"),
            ("trailing_blank", "a\n\n", "trailing blank"),
            ("nul", "a\x00b\n", "NUL"),
        ]
        for name, text, needle in cases:
            r = tool.check_text(text)
            check(name, not r["ok"] and any(needle in p for p in r["problems"]), r)
        check("unix_rejects_crlf", not tool.check_text("a\r\n", unix=True)["ok"])
        check("unix_allows_lf", tool.check_text("a\n", unix=True)["ok"])
        check("bad_utf8", not tool.check_bytes(b"\xff\xfe\n")["ok"])
        check("counts", tool.check_text("a\nb\n")["lf"] == 2)
        ok = run_cli([str(HERE / "sample.txt")])
        check("cli_ok0", ok.returncode == 0 and "ok" in ok.stdout, (ok.returncode, ok.stdout, ok.stderr))
        js = run_cli(["--format", "json", str(HERE / "sample.txt")])
        try: parsed = json.loads(js.stdout); jok = parsed["ok"] is True and len(parsed["files"]) == 1
        except Exception: jok = False
        check("cli_json0", jok and js.returncode == 0, (js.returncode, js.stdout[:200]))
        bad = td / "bad.txt"; bad.write_text("a  \nb", encoding="utf-8")
        bc = run_cli([str(bad)])
        check("cli_findings1", bc.returncode == 1 and "trailing whitespace" in bc.stderr, (bc.returncode, bc.stdout, bc.stderr))
        crlf = td / "crlf.txt"; crlf.write_bytes(b"a\r\n")
        check("cli_unix1", run_cli(["--unix", str(crlf)]).returncode == 1)
        check("cli_unix_ok0", run_cli(["--unix", str(HERE / "sample.txt")]).returncode == 0)
        check("cli_multi0", run_cli([str(HERE / "sample.txt"), str(HERE / "sample.txt")]).returncode == 0)
        check("cli_usage2", run_cli([]).returncode == 2)
        check("cli_missing2", run_cli([str(td / "nope.txt")]).returncode == 2)
        check("cli_bad_format2", run_cli(["--format", "yaml", str(HERE / "sample.txt")]).returncode == 2)
        check("cli_unknown2", run_cli(["--nope", str(HERE / "sample.txt")]).returncode == 2)
        check("cli_help0", run_cli(["--help"]).returncode == 0)
    code = (HERE / "line_check.py").read_text()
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
