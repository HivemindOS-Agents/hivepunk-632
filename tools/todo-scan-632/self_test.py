#!/usr/bin/env python3
"""Self-test for todo_scan.py on inline/temp data. No network."""
import json, subprocess, sys, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import todo_scan as tool
SAMPLE_TEXT = "def helper():\n    return 42\n"
FAILED = []
def check(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name + ((" " + str(detail)) if not cond else ""))
    if not cond: FAILED.append(name)
    return bool(cond)
def run_cli(args):
    return subprocess.run([sys.executable, "todo_scan.py"] + args, cwd=str(HERE), capture_output=True, text=True)
def main():
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        clean = td / "clean.py"; clean.write_text(SAMPLE_TEXT, encoding="utf-8")
        rep = tool.check_file(str(clean))
        check("sample_ok", rep["ok"] and not rep["found"] and rep["count"] == 0, rep)
        check("empty_ok", tool.scan_text("")["count"] == 0)
        check("whole_word_only", tool.scan_text("TODOS TODOX xTODO\n")["count"] == 0)
        r = tool.scan_text("# TODO: fix\npass  # FIXME later\n")
        check("two_markers", r["found"] and r["count"] == 2 and r["by_label"] == {"TODO": 1, "FIXME": 1}, r)
        check("marker_lines", [f["line"] for f in r["findings"]] == [1, 2], r)
        r = tool.scan_text("TODO and HACK FIXME\n")
        check("multi_per_line", r["count"] == 3, r)
        r = tool.scan_text("# TODO x\n# FIXME y\n", labels=["TODO"])
        check("custom_labels", r["count"] == 1 and r["findings"][0]["label"] == "TODO", r)
        r = tool.scan_text(b"\xff\xfe TODO\n")
        check("bad_utf8_problem", not r["ok"] and r["problems"], r)
        marked = td / "marked.py"; marked.write_text("# BUG: crash\n# XXX cleanup\n", encoding="utf-8")
        rep = tool.scan_file(str(marked))
        check("file_markers", rep["count"] == 2 and rep["by_label"] == {"BUG": 1, "XXX": 1}, rep)
        note = td / "note.md"; note.write_text("TODO in docs\n", encoding="utf-8")
        rep = tool.scan_dir(str(td), exts=[".py"])
        check("dir_ext_filter", rep["count"] == 2 and all(f["file"].endswith(".py") for f in rep["findings"]), rep)
        rep = tool.scan(str(td))
        check("dir_all", rep["count"] == 3, rep)
        ok = run_cli([str(marked)])
        check("cli_found0", ok.returncode == 0 and "BUG" in ok.stdout and "marked.py:1" in ok.stdout, (ok.returncode, ok.stdout, ok.stderr))
        check("cli_clean1", run_cli([str(clean)]).returncode == 1)
        js = run_cli(["--format", "json", str(marked)])
        try: parsed = json.loads(js.stdout); jok = parsed["found"] is True and parsed["count"] == 2 and parsed["by_label"]["BUG"] == 1
        except Exception: jok = False
        check("cli_json0", jok and js.returncode == 0, (js.returncode, js.stdout[:200]))
        js1 = run_cli(["--format", "json", str(clean)])
        try: p1 = json.loads(js1.stdout); j1 = p1["found"] is False and p1["count"] == 0
        except Exception: j1 = False
        check("cli_json_clean1", j1 and js1.returncode == 1, (js1.returncode, js1.stdout[:200]))
        check("cli_usage2", run_cli([]).returncode == 2)
        check("cli_missing2", run_cli([str(td / "nope.py")]).returncode == 2)
        check("cli_bad_format2", run_cli(["--format", "yaml", str(marked)]).returncode == 2)
        check("cli_unknown2", run_cli(["--nope", str(marked)]).returncode == 2)
        check("cli_help0", run_cli(["--help"]).returncode == 0)
    code = (HERE / "todo_scan.py").read_text()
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
