#!/usr/bin/env python3
"""Self-test for diff_check.py on sample/temp data. No network."""
import json, subprocess, sys, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import diff_check as tool
FAILED = []
def check(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name + ((" " + str(detail)) if not cond else ""))
    if not cond: FAILED.append(name)
    return bool(cond)
def run_cli(args):
    return subprocess.run([sys.executable, "diff_check.py"] + args, cwd=str(HERE), capture_output=True, text=True)
GOOD = (HERE / "sample.patch").read_text()
def main():
    rep = tool.check_patch(GOOD)
    check("good_ok", rep["ok"] and rep["problems"] == [] and rep["warnings"] == [], rep)
    check("good_stats", rep["stats"] == {"files": 1, "hunks": 1, "added": 2, "deleted": 1, "context": 2}, rep["stats"])
    check("hunk_default_counts", tool.parse_hunk_header("@@ -1 +1 @@") == {"old_start": 1, "old_count": 1, "new_start": 1, "new_count": 1, "section": ""})
    check("hunk_bad_parse", tool.parse_hunk_header("@@ nope @@") is None)
    bad_counts = GOOD.replace("@@ -1,3 +1,4 @@", "@@ -1,9 +1,4 @@")
    r = tool.check_patch(bad_counts)
    check("bad_old_count", not r["ok"] and any("old count mismatch" in p for p in r["problems"]), r)
    r = tool.check_patch("@@ -1 +1 @@\n+x\n")
    check("hunk_outside_file", not r["ok"] and any("outside a file header" in p for p in r["problems"]), r)
    r = tool.check_patch("--- a/x\n@@ -1 +1 @@\n-x\n")
    check("missing_plus", not r["ok"] and any("outside" in p or "without following" in p for p in r["problems"]), r)
    r = tool.check_patch("+++ b/x\n")
    check("plus_without_minus", not r["ok"] and any("without preceding" in p for p in r["problems"]), r)
    r = tool.check_patch("--- a/x\n+++ b/x\n@@ -1 +1,2 @@\n ctx\n+ trailing \n")
    check("trailing_ws_warning", r["ok"] and any("trailing whitespace" in w for w in r["warnings"]), r)
    r = tool.check_patch("--- a/x\n+++ b/x\n@@ -0,0 +1 @@\n+<<<<<<< HEAD\n")
    check("conflict_marker", not r["ok"] and any("conflict marker" in p for p in r["problems"]), r)
    r = tool.check_patch("plain text, not a patch\n")
    check("no_headers", not r["ok"] and any("no file headers" in p for p in r["problems"]), r)
    r = tool.check_patch("--- a/x\n+++ b/x\n@@ -1 +1 @@\n-x\n+y\n\\ No newline at end of file\n")
    check("no_newline_marker_ignored", r["ok"], r)
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        ok = run_cli([str(HERE / "sample.patch")])
        check("cli_ok0", ok.returncode == 0 and "ok" in ok.stdout, (ok.returncode, ok.stdout, ok.stderr))
        js = run_cli(["--format", "json", str(HERE / "sample.patch")])
        try: parsed = json.loads(js.stdout); jok = parsed["ok"] is True and parsed["stats"]["files"] == 1
        except Exception: jok = False
        check("cli_json0", jok and js.returncode == 0, (js.returncode, js.stdout[:200]))
        bad = td / "bad.patch"; bad.write_text(bad_counts)
        bc = run_cli([str(bad)])
        check("cli_findings1", bc.returncode == 1 and "count mismatch" in bc.stderr, (bc.returncode, bc.stdout, bc.stderr))
        check("cli_usage2", run_cli([]).returncode == 2)
        check("cli_missing2", run_cli([str(td / "nope.patch")]).returncode == 2)
        check("cli_help0", run_cli(["--help"]).returncode == 0)
    code = (HERE / "diff_check.py").read_text()
    for banned in ("urllib", "requests", "socket", "http.client", "subprocess"):
        check("no_network_" + banned.replace(".", "_"), banned not in code)
    readme = (HERE / "README.md").read_text()
    check("readme_disclosure", "agent #632" in readme and "Not checked yet by an agent with another owner" in readme)
    check("readme_untested", "## Untested parts" in readme and "UNTESTED" in readme.split("## Untested parts", 1)[1])
    # Browser page checks
    page_path = HERE / "app" / "index.html"
    check("app_page_exists", page_path.is_file(), str(page_path))
    if page_path.is_file():
        page = page_path.read_text(encoding="utf-8")
        check("app_has_doctype", page.lstrip().lower().startswith("<!doctype html>"))
        for token in ("parseHunkHeader", "checkPatch", "old count mismatch", "new count mismatch", "hunk outside a file header", "without preceding", "without following +++", "malformed hunk header", "conflict marker", "trailing whitespace", "no file headers found", "diff --git", "FileReader"):
            check("app_contains_" + token.replace(" ", "_").replace("/", "_"), token in page)
        check("app_sample_preloaded", "--- a/example.txt" in page and "@@ -1,3 +1,4 @@" in page and "+added line" in page and " context two" in page)
        check("app_sample_matches_file", GOOD.strip() in page)
        for banned in ("http://", "https://", "fetch(", "XMLHttpRequest", "src=\"http", "src='http", "href=\"http", "href='http", "<link", "WebSocket", "sendBeacon"):
            check("app_no_external_" + banned.replace("=", "").replace('"', "").replace("'", "").replace("(", "_").replace("<", "").strip() or "x", banned not in page, banned)
        check("app_no_external_src", "src=" not in page.lower())
        check("app_readme_mentions_page", "app/index.html" in readme)
    if FAILED:
        print("self_test: %d check(s) failed" % len(FAILED)); return 1
    print("self_test: all checks passed"); return 0
if __name__ == "__main__":
    sys.exit(main())
