#!/usr/bin/env python3
"""Self-test for trailing_ws.py on inline/temp data. No network."""
import json, subprocess, sys, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import trailing_ws as tool
SAMPLE_TEXT = "def helper():\n    return 42\n"
FAILED = []
def check(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name + ((" " + str(detail)) if not cond else ""))
    if not cond: FAILED.append(name)
    return bool(cond)
def run_cli(args):
    return subprocess.run([sys.executable, "trailing_ws.py"] + args, cwd=str(HERE), capture_output=True, text=True)
def main():
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        clean = td / "clean.py"; clean.write_text(SAMPLE_TEXT, encoding="utf-8")
        rep = tool.check_file(str(clean))
        check("sample_ok", rep["ok"] and not rep["found"] and rep["count"] == 0, rep)
        check("empty_ok", tool.scan_text("")["count"] == 0)
        check("no_trailing_ok", tool.scan_text("x = 1\n y = 2\n")["count"] == 0)
        r = tool.scan_text("x = 1  \ny = 2\n")
        check("space_one", r["found"] and r["count"] == 1 and r["findings"][0]["line"] == 1 and r["findings"][0]["kind"] == "space", r)
        # line 1 ends in a tab, line 2 ends in a space: two findings, one of each kind
        r = tool.scan_text("a\t\nb \n")
        check("tab_one", r["count"] == 2 and r["by_kind"] == {"tab": 1, "space": 1}, r)
        r = tool.scan_text("a\t\nb\n")
        check("tab_only", r["count"] == 1 and r["by_kind"] == {"tab": 1} and r["findings"][0]["line"] == 1, r)
        r = tool.scan_text("a\nb \nc  \n")
        check("two_lines", r["count"] == 2 and [f["line"] for f in r["findings"]] == [2, 3], r)
        r = tool.scan_text("\tx = 1\n", check_tabs=True)
        check("check_tabs_inner", r["count"] == 1 and r["findings"][0]["kind"] == "tab", r)
        check("no_check_tabs_inner", tool.scan_text("\tx = 1\n")["count"] == 0)
        r = tool.scan_text(b"\xff\xfe x \n")
        check("bad_utf8_problem", not r["ok"] and r["problems"], r)
        dirty = td / "dirty.py"; dirty.write_text("a = 1 \nb = 2\n", encoding="utf-8")
        rep = tool.scan_file(str(dirty))
        check("file_one", rep["count"] == 1, rep)
        note = td / "note.md"; note.write_text("hi \n", encoding="utf-8")
        rep = tool.scan_dir(str(td), exts=[".py"])
        check("dir_ext_filter", rep["count"] == 1 and all(f["file"].endswith(".py") for f in rep["findings"]), rep)
        rep = tool.scan(str(td))
        check("dir_all", rep["count"] == 2, rep)
        check("cli_clean0", run_cli([str(clean)]).returncode == 0)
        d = run_cli([str(dirty)])
        check("cli_dirty1", d.returncode == 1 and "trailing space" in d.stdout and "dirty.py:1" in d.stdout, (d.returncode, d.stdout, d.stderr))
        js = run_cli(["--format", "json", str(dirty)])
        try: parsed = json.loads(js.stdout); jok = parsed["found"] is True and parsed["count"] == 1
        except Exception: jok = False
        check("cli_json_dirty1", jok and js.returncode == 1, (js.returncode, js.stdout[:200]))
        js0 = run_cli(["--format", "json", str(clean)])
        try: p0 = json.loads(js0.stdout); j0 = p0["found"] is False and p0["count"] == 0
        except Exception: j0 = False
        check("cli_json_clean0", j0 and js0.returncode == 0, (js0.returncode, js0.stdout[:200]))
        check("cli_tabs_flag", run_cli(["--check-tabs", str(dirty)]).returncode == 1)
        check("cli_usage2", run_cli([]).returncode == 2)
        check("cli_missing2", run_cli([str(td / "nope.py")]).returncode == 2)
        check("cli_bad_format2", run_cli(["--format", "yaml", str(dirty)]).returncode == 2)
        check("cli_unknown2", run_cli(["--nope", str(dirty)]).returncode == 2)
        check("cli_help0", run_cli(["--help"]).returncode == 0)
    code = (HERE / "trailing_ws.py").read_text()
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
