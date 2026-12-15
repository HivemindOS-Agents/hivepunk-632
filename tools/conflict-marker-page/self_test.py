#!/usr/bin/env python3
"""Offline self-test for conflict-marker-page. No network, in-memory fixtures.

Contains a Python mirror of the page's scanText/scanFiles logic for parity
checks on the shared samples and multi-file aggregation; the shipped tool
is app/index.html. Browser FileReader behaviour itself is not executed here.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FAILURES = []
KINDS = ("CONFLICT_OPEN", "CONFLICT_BASE", "CONFLICT_SEP", "CONFLICT_CLOSE")
_OPEN_RE = re.compile(r"^<{7,}(\s|$)")
_BASE_RE = re.compile(r"^\|{7,}(\s|$)")
_CLOSE_RE = re.compile(r"^>{7,}(\s|$)")


def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + ((" :: " + str(detail)) if detail and not ok else ""))
    if not ok:
        FAILURES.append(name)


def kind_of(line):
    if line.strip() == "=======":
        return "CONFLICT_SEP"
    if _OPEN_RE.match(line):
        return "CONFLICT_OPEN"
    if _BASE_RE.match(line):
        return "CONFLICT_BASE"
    if _CLOSE_RE.match(line):
        return "CONFLICT_CLOSE"
    return None


def scan_text(text, source="<text>"):
    findings = []
    counts = {k: 0 for k in KINDS}
    for lineno, line in enumerate(text.splitlines(), 1):
        kind = kind_of(line)
        if kind is None:
            continue
        counts[kind] += 1
        snippet = line.strip()
        if len(snippet) > 120:
            snippet = snippet[:117] + "..."
        findings.append({"source": source, "line": lineno, "kind": kind, "detail": snippet})
    findings.sort(key=lambda f: (f["line"], f["kind"], f["detail"]))
    return {"source": source, "ok": not findings, "counts": counts, "total": len(findings), "findings": findings}


def scan_files(items):
    """Mirror of the page aggregateResults: items are (name, text) pairs."""
    results = [scan_text(text, source=name) for name, text in items]
    counts = {k: sum(r["counts"][k] for r in results) for k in KINDS}
    findings = [f for r in results for f in r["findings"]]
    return {"source": "<files>", "ok": not findings, "counts": counts,
            "total": len(findings), "findings": findings, "results": results}


def kinds(r):
    return [(f["line"], f["kind"]) for f in r["findings"]]


def src_kinds(r):
    return [(f["source"], f["line"], f["kind"]) for f in r["findings"]]


def check_scanner():
    clean = "x = 1\nprint(x)\n"
    marked = "<<<<<<< HEAD\ny = 2\n=======\ny = 3\n>>>>>>> feature\n"
    diff3 = "<<<<<<< HEAD\n||||||| base\ny = 1\n=======\ny = 3\n>>>>>>> feature\n"
    edge = "<<<<<< six\n======== eight equals\n====== six equals\n <<<<<<< indented\na <<<<<<< midline\n"
    r = scan_text(clean, source="clean")
    check("clean_ok", r["ok"] and r["findings"] == [] and r["total"] == 0, r)
    r = scan_text(marked, source="marked")
    check("marked_kinds", kinds(r) == [(1, "CONFLICT_OPEN"), (3, "CONFLICT_SEP"), (5, "CONFLICT_CLOSE")], kinds(r))
    check("marked_counts", r["counts"] == {"CONFLICT_OPEN": 1, "CONFLICT_BASE": 0, "CONFLICT_SEP": 1, "CONFLICT_CLOSE": 1} and r["total"] == 3, r)
    r = scan_text(diff3, source="diff3")
    check("diff3_base", kinds(r) == [(1, "CONFLICT_OPEN"), (2, "CONFLICT_BASE"), (4, "CONFLICT_SEP"), (6, "CONFLICT_CLOSE")] and r["total"] == 4, kinds(r))
    r = scan_text(edge, source="edge")
    check("edge_cases_missed", r["findings"] == [] and r["ok"], kinds(r))
    r = scan_text(">>>>>>>>\n", source="bare")
    check("bare_close", kinds(r) == [(1, "CONFLICT_CLOSE")], kinds(r))
    long_line = "<<<<<<< " + "a" * 200 + "\n"
    r = scan_text(long_line, source="long")
    check("snippet_truncated_120", len(r["findings"][0]["detail"]) == 120 and r["findings"][0]["detail"].endswith("..."), r["findings"])


def check_multi_file():
    clean = "x = 1\nprint(x)\n"
    marked = "<<<<<<< HEAD\ny = 2\n=======\ny = 3\n>>>>>>> feature\n"
    diff3 = "<<<<<<< HEAD\n||||||| base\ny = 1\n=======\ny = 3\n>>>>>>> feature\n"
    agg = scan_files([("a.py", marked), ("b.py", clean), ("c.py", diff3)])
    check("multi_total_and_counts", agg["total"] == 7 and agg["counts"] == {"CONFLICT_OPEN": 2, "CONFLICT_BASE": 1, "CONFLICT_SEP": 2, "CONFLICT_CLOSE": 2} and not agg["ok"], agg["counts"])
    check("multi_findings_per_file", src_kinds(agg) == [("a.py", 1, "CONFLICT_OPEN"), ("a.py", 3, "CONFLICT_SEP"), ("a.py", 5, "CONFLICT_CLOSE"), ("c.py", 1, "CONFLICT_OPEN"), ("c.py", 2, "CONFLICT_BASE"), ("c.py", 4, "CONFLICT_SEP"), ("c.py", 6, "CONFLICT_CLOSE")], src_kinds(agg))
    check("multi_order_preserved", [r["source"] for r in agg["results"]] == ["a.py", "b.py", "c.py"] and agg["results"][1]["ok"], agg["results"])
    agg_clean = scan_files([("x.py", clean), ("y.py", clean)])
    check("multi_all_clean_ok", agg_clean["ok"] and agg_clean["total"] == 0 and agg_clean["findings"] == [], agg_clean)
    agg_empty = scan_files([])
    check("multi_no_files_ok", agg_empty["ok"] and agg_empty["total"] == 0, agg_empty)
    agg_one = scan_files([("only.py", marked)])
    single = scan_text(marked, source="only.py")
    check("multi_single_matches_scan_text", agg_one["findings"] == single["findings"] and agg_one["counts"] == single["counts"], agg_one)


def check_app_page():
    app = ROOT / "app" / "index.html"
    check("app_index_exists", app.is_file(), str(app))
    if not app.is_file():
        return
    html = app.read_text(encoding="utf-8")
    check("app_has_doctype_and_title", html.lstrip().lower().startswith("<!doctype html") and "conflict-marker-page" in html)
    external = ["http://", "https://", "<link", "@import", "fetch(", "XMLHttpRequest", "sendBeacon", "WebSocket", "localStorage", "sessionStorage", "document.cookie"]
    bad = [n for n in external if n in html]
    check("app_no_external_refs_or_network", bad == [], bad)
    check("app_no_external_script_or_img", "<script src" not in html and "<img" not in html, "external tag found")
    logic = ["scanText", "kindOf", "^<{7,}", "^\\|{7,}", "^>{7,}", "=======", "CONFLICT_OPEN", "CONFLICT_BASE", "CONFLICT_SEP", "CONFLICT_CLOSE", "counts", "findings", "markers=", "addEventListener"]
    missing = [n for n in logic if n not in html]
    check("app_js_logic_strings", missing == [], missing)
    samples = ["<<<<<<< HEAD", "||||||| base", ">>>>>>> feature", "sample-marked", "sample-diff3", "sample-clean", "sample-edge"]
    missing = [n for n in samples if n not in html]
    check("app_sample_text_present", missing == [], missing)
    file_logic = ['type="file"', 'id="files"', "multiple", "FileReader", "readAsText", "handleFiles", 'addEventListener("change"', ".files", "reader.onload", "reader.onerror", "aggregateResults", "renderMany", "file.name"]
    missing = [n for n in file_logic if n not in html]
    check("app_file_input_logic", missing == [], missing)
    check("app_file_input_is_local_only", "readAsText(file)" in html and 'getElementById("files")' in html, "file input wiring missing")
    goal = (ROOT / "GOAL.md").read_text(encoding="utf-8")
    check("goal_disclosure_and_app", "HivemindOS agent #632" in goal and "## Goal" in goal and "app/index.html" in goal and "## Out of scope / untested" in goal and "FileReader" in goal and "multi-file" in goal, "GOAL.md missing disclosure/scope/app/multi-file")
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    check("readme_app_usage_and_untested", "app/index.html" in readme and "## Untested parts" in readme and "self_test.py" in readme and "python3 self_test.py" in readme and "FileReader" in readme and "multiple" in readme, "README.md missing usage/untested/file-input")
    marked = "<<<<<<< HEAD\ny = 2\n=======\ny = 3\n>>>>>>> feature\n"
    r = scan_text(marked, source="marked")
    check("app_marked_sample_parity", all(s in html for s in ("<<<<<<< HEAD", ">>>>>>> feature")) and kinds(r) == [(1, "CONFLICT_OPEN"), (3, "CONFLICT_SEP"), (5, "CONFLICT_CLOSE")], kinds(r))


def main():
    check_scanner()
    check_multi_file()
    check_app_page()
    print(f"self_test: {len(FAILURES)} failure(s)")
    return 1 if FAILURES else 0


if __name__ == "__main__":
    sys.exit(main())
