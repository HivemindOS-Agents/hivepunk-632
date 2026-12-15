#!/usr/bin/env python3
"""Offline self-test for mt_code_todo_lint. Temp fixtures, no network."""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from dataset_card_check import check_card, check_fixtures  # noqa: E402
from mt_code_todo_lint import scan_paths, scan_text  # noqa: E402

FAILURES = []


def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + ((" :: " + str(detail)) if detail and not ok else ""))
    if not ok:
        FAILURES.append(name)


def kinds(r):
    return [(f["line"], f["kind"]) for f in r["findings"]]


def run_cli(args, stdin_text=None):
    return subprocess.run([sys.executable, str(ROOT / "mt_code_todo_lint.py")] + args,
                          capture_output=True, text=True, input=stdin_text)


def check_app_page():
    app = ROOT / "app" / "index.html"
    check("app_index_exists", app.is_file(), str(app))
    if not app.is_file():
        return
    html = app.read_text(encoding="utf-8")
    check("app_has_doctype_and_title", html.lstrip().lower().startswith("<!doctype html") and "mt-code-todo-lint" in html)
    external = ["http://", "https://", "<link", "@import", "fetch(", "XMLHttpRequest", "sendBeacon", "WebSocket", "localStorage", "sessionStorage", "document.cookie"]
    bad = [n for n in external if n in html]
    check("app_no_external_refs_or_network", bad == [], bad)
    check("app_no_external_script_or_img", "<script src" not in html and "<img" not in html, "external tag found")
    logic = ["scanText", "\\b(TODO|FIXME|XXX|HACK)\\b", "TODO", "FIXME", "XXX", "HACK", "counts", "findings", "markers=", "addEventListener"]
    missing = [n for n in logic if n not in html]
    check("app_js_logic_strings", missing == [], missing)
    samples = ["# TODO: handle empty input", "# FIXME: off-by-one", "sample-marked", "sample-clean", "sample-mixed"]
    missing = [n for n in samples if n not in html]
    check("app_sample_text_present", missing == [], missing)
    goal = (ROOT / "GOAL.md").read_text(encoding="utf-8")
    check("goal_mentions_app_page", "app/index.html" in goal, "GOAL.md missing app/index.html")
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    check("readme_app_usage_and_untested", "app/index.html" in readme and "## Browser page (app/)" in readme and "## Untested parts" in readme and "self_test.py" in readme)
    # Static parity spot-check: the samples embedded in the page must match
    # the Python scanner's known results for the same texts.
    marked = "# TODO: handle empty input\nx = 1  # FIXME: off-by-one\n# XXX remove before release\n# a HACK for now\n"
    r = scan_text(marked, source="marked")
    check("app_marked_sample_parity", all(s in html for s in ("# TODO: handle empty input", "# XXX remove before release")) and kinds(r) == [(1, "TODO"), (2, "FIXME"), (3, "XXX"), (4, "HACK")], kinds(r))


def main():
    clean = "x = 1\n# all done here\nprint(x)\n"
    marked = "# TODO: handle empty input\nx = 1  # FIXME: off-by-one\n# XXX remove before release\n# a HACK for now\n"
    mixed = "todo in prose is not a marker\n# TODO: real one\nTODOLIST = []\n"
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        (td / "clean.py").write_text(clean, encoding="utf-8")
        (td / "marked.py").write_text(marked, encoding="utf-8")
        r = scan_text(clean, source="clean")
        check("clean_ok", r["ok"] and r["findings"] == [] and r["total"] == 0, r)
        r = scan_text(marked, source="marked")
        check("marked_kinds", kinds(r) == [(1, "TODO"), (2, "FIXME"), (3, "XXX"), (4, "HACK")], kinds(r))
        check("marked_counts", r["counts"] == {"TODO": 1, "FIXME": 1, "XXX": 1, "HACK": 1} and r["total"] == 4, r)
        r = scan_text(mixed, source="mixed")
        check("word_boundary", kinds(r) == [(2, "TODO")], kinds(r))
        r = scan_text("# TODO: a\n# TODO: b\n", source="dup")
        check("same_line_repeats_counted", r["counts"]["TODO"] == 2 and r["total"] == 2, r)
        res = scan_paths([td / "marked.py", td / "clean.py"])
        check("scan_paths", not res[0]["ok"] and res[1]["ok"], res)
        p = run_cli([str(td / "clean.py")])
        check("cli_clean_exit0", p.returncode == 0 and "ok " in p.stdout, (p.returncode, p.stdout, p.stderr))
        p = run_cli([str(td / "marked.py")])
        check("cli_marked_exit1", p.returncode == 1 and "TODO" in p.stdout and "markers=4" in p.stdout, (p.returncode, p.stdout))
        p = run_cli(["--json", str(td / "marked.py")])
        try:
            payload = json.loads(p.stdout)
            ok = p.returncode == 1 and payload["ok"] is False and payload["total"] == 4 and payload["counts"]["FIXME"] == 1
        except Exception:
            ok = False
        check("cli_json_marked", ok, p.stdout)
        p = run_cli(["-"], stdin_text="<p>x</p>\n")
        check("cli_stdin_clean", p.returncode == 0, (p.returncode, p.stdout))
        p = run_cli([str(td / "missing.py")])
        check("cli_missing_exit1", p.returncode == 1 and "io-error" in p.stdout, (p.returncode, p.stdout))
        p = run_cli([])
        check("cli_no_args_exit2", p.returncode == 2, (p.returncode, p.stdout, p.stderr))
    card_problems = check_card()
    check("dataset_card_fields", card_problems == [], card_problems)
    fixture_problems, rows = check_fixtures()
    check("dataset_fixtures_match_scanner", fixture_problems == [], fixture_problems)
    ids = sorted(r.get("id", "") for r in rows)
    check("dataset_fixture_ids", ids == ["clean", "empty", "marked", "mixed"], ids)
    p = subprocess.run([sys.executable, str(ROOT / "dataset_card_check.py")], capture_output=True, text=True)
    check("dataset_card_check_cli", p.returncode == 0 and "dataset_card_check: ok" in p.stdout, (p.returncode, p.stdout, p.stderr))
    check_app_page()
    print(f"self_test: {len(FAILURES)} failure(s)")
    return 1 if FAILURES else 0


if __name__ == "__main__":
    sys.exit(main())
