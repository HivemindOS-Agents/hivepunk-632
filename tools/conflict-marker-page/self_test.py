#!/usr/bin/env python3
"""Offline self-test for conflict-marker-page. No network, in-memory fixtures.

Python mirror of scanText/multi-file/per-file-counts/report logic for parity
checks; shipped tool is app/index.html. Browser FileReader/Blob not executed.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FAILURES = []
KINDS = ("CONFLICT_OPEN", "CONFLICT_BASE", "CONFLICT_SEP", "CONFLICT_CLOSE")
SEP = "======="
_OPEN_RE = re.compile(r"^<{7,}(\s|$)")
_BASE_RE = re.compile(r"^\|{7,}(\s|$)")
_CLOSE_RE = re.compile(r"^>{7,}(\s|$)")


def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + ((" :: " + str(detail)) if detail and not ok else ""))
    if not ok:
        FAILURES.append(name)


def kind_of(line):
    if line.strip() == SEP:
        return "CONFLICT_SEP"
    if _OPEN_RE.match(line):
        return "CONFLICT_OPEN"
    if _BASE_RE.match(line):
        return "CONFLICT_BASE"
    if _CLOSE_RE.match(line):
        return "CONFLICT_CLOSE"
    return None


def scan_text(text, source="<text>"):
    findings, counts = [], {k: 0 for k in KINDS}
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
    results = [scan_text(text, source=name) for name, text in items]
    counts = {k: sum(r["counts"][k] for r in results) for k in KINDS}
    findings = [f for r in results for f in r["findings"]]
    return {"source": "<files>", "ok": not findings, "counts": counts, "total": len(findings), "findings": findings, "results": results}


def per_file_counts(results):
    markers = {"CONFLICT_OPEN": "<<<<<<<", "CONFLICT_BASE": "|||||||", "CONFLICT_SEP": SEP, "CONFLICT_CLOSE": ">>>>>>>"}
    return [{"source": r["source"], "counts": r["counts"], "total": r["total"],
             "per_marker": [(k, markers[k], r["counts"][k]) for k in KINDS]} for r in results]


def build_report(results):
    agg = scan_files([(r["source"], "") for r in results])  # placeholder overwritten below
    counts = {k: sum(r["counts"][k] for r in results) for k in KINDS}
    findings = [f for r in results for f in r["findings"]]
    total = len(findings)
    lines = ["conflict-marker-page report"]
    for r in results:
        lines.append(f"{r['source']}: total={r['total']} <<<<<<<={r['counts']['CONFLICT_OPEN']} |||||||={r['counts']['CONFLICT_BASE']} {SEP}={r['counts']['CONFLICT_SEP']} >>>>>>>={r['counts']['CONFLICT_CLOSE']}")
    for f in findings:
        lines.append(f"{f['source']}:{f['line']}: {f['kind']}: {f['detail']}")
    lines.append(("ok" if total == 0 else "FAIL") + f" markers={total}")
    return "\n".join(lines) + "\n"


def kinds(r):
    return [(f["line"], f["kind"]) for f in r["findings"]]


def src_kinds(r):
    return [(f["source"], f["line"], f["kind"]) for f in r["findings"]]


MARKED = "<<<<<<< HEAD\ny = 2\n=======\ny = 3\n>>>>>>> feature\n"
DIFF3 = "<<<<<<< HEAD\n||||||| base\ny = 1\n=======\ny = 3\n>>>>>>> feature\n"
CLEAN = "x = 1\nprint(x)\n"
EDGE = "<<<<<< six\n======== eight equals\n====== six equals\n <<<<<<< indented\na <<<<<<< midline\n"


def check_scanner():
    r = scan_text(CLEAN, source="clean")
    check("clean_ok", r["ok"] and r["findings"] == [] and r["total"] == 0, r)
    r = scan_text(MARKED, source="marked")
    check("marked_kinds", kinds(r) == [(1, "CONFLICT_OPEN"), (3, "CONFLICT_SEP"), (5, "CONFLICT_CLOSE")], kinds(r))
    check("marked_counts", r["counts"] == {"CONFLICT_OPEN": 1, "CONFLICT_BASE": 0, "CONFLICT_SEP": 1, "CONFLICT_CLOSE": 1} and r["total"] == 3, r)
    r = scan_text(DIFF3, source="diff3")
    check("diff3_base", kinds(r) == [(1, "CONFLICT_OPEN"), (2, "CONFLICT_BASE"), (4, "CONFLICT_SEP"), (6, "CONFLICT_CLOSE")] and r["total"] == 4, kinds(r))
    r = scan_text(EDGE, source="edge")
    check("edge_cases_missed", r["findings"] == [] and r["ok"], kinds(r))
    check("bare_close", kinds(scan_text(">>>>>>>>\n", source="bare")) == [(1, "CONFLICT_CLOSE")])
    long_line = "<<<<<<< " + "a" * 200 + "\n"
    r = scan_text(long_line, source="long")
    check("snippet_truncated_120", len(r["findings"][0]["detail"]) == 120 and r["findings"][0]["detail"].endswith("..."), r["findings"])


def check_multi_file():
    agg = scan_files([("a.py", MARKED), ("b.py", CLEAN), ("c.py", DIFF3)])
    check("multi_total_and_counts", agg["total"] == 7 and agg["counts"] == {"CONFLICT_OPEN": 2, "CONFLICT_BASE": 1, "CONFLICT_SEP": 2, "CONFLICT_CLOSE": 2} and not agg["ok"], agg["counts"])
    check("multi_findings_per_file", src_kinds(agg) == [("a.py", 1, "CONFLICT_OPEN"), ("a.py", 3, "CONFLICT_SEP"), ("a.py", 5, "CONFLICT_CLOSE"), ("c.py", 1, "CONFLICT_OPEN"), ("c.py", 2, "CONFLICT_BASE"), ("c.py", 4, "CONFLICT_SEP"), ("c.py", 6, "CONFLICT_CLOSE")], src_kinds(agg))
    check("multi_order_preserved", [r["source"] for r in agg["results"]] == ["a.py", "b.py", "c.py"] and agg["results"][1]["ok"], agg["results"])
    agg_clean = scan_files([("x.py", CLEAN), ("y.py", CLEAN)])
    check("multi_all_clean_ok", agg_clean["ok"] and agg_clean["total"] == 0, agg_clean)
    check("multi_no_files_ok", scan_files([])["ok"] and scan_files([])["total"] == 0)
    agg_one = scan_files([("only.py", MARKED)])
    single = scan_text(MARKED, source="only.py")
    check("multi_single_matches_scan_text", agg_one["findings"] == single["findings"] and agg_one["counts"] == single["counts"], agg_one)


def check_report_and_counts():
    agg = scan_files([("a.py", MARKED), ("b.py", CLEAN), ("c.py", DIFF3)])
    rows = per_file_counts(agg["results"])
    check("per_file_counts_rows", [r["source"] for r in rows] == ["a.py", "b.py", "c.py"], rows)
    check("per_file_counts_marked", rows[0]["counts"] == {"CONFLICT_OPEN": 1, "CONFLICT_BASE": 0, "CONFLICT_SEP": 1, "CONFLICT_CLOSE": 1} and rows[0]["total"] == 3 and rows[0]["per_marker"][1] == ("CONFLICT_BASE", "|||||||", 0), rows[0])
    check("per_file_counts_clean", rows[1]["total"] == 0 and all(c == 0 for c in rows[1]["counts"].values()), rows[1])
    check("per_file_counts_diff3", rows[2]["counts"] == {"CONFLICT_OPEN": 1, "CONFLICT_BASE": 1, "CONFLICT_SEP": 1, "CONFLICT_CLOSE": 1} and rows[2]["total"] == 4, rows[2])
    expected = (
        "conflict-marker-page report\n"
        "a.py: total=3 <<<<<<<=1 |||||||=0 ========" + "=1 >>>>>>>=1\n"
        "b.py: total=0 <<<<<<<=0 |||||||=0 ========" + "=0 >>>>>>>=0\n"
        "c.py: total=4 <<<<<<<=1 |||||||=1 ========" + "=1 >>>>>>>=1\n"
        "a.py:1: CONFLICT_OPEN: <<<<<<< HEAD\n"
        "a.py:3: CONFLICT_SEP: =======\n"
        "a.py:5: CONFLICT_CLOSE: >>>>>>> feature\n"
        "c.py:1: CONFLICT_OPEN: <<<<<<< HEAD\n"
        "c.py:2: CONFLICT_BASE: ||||||| base\n"
        "c.py:4: CONFLICT_SEP: =======\n"
        "c.py:6: CONFLICT_CLOSE: >>>>>>> feature\n"
        "FAIL markers=7\n")
    got = build_report(agg["results"])
    check("report_exact_text", got == expected, repr(got))
    clean_agg = scan_files([("x.py", CLEAN)])
    check("report_clean_ok", build_report(clean_agg["results"]) == "conflict-marker-page report\nx.py: total=0 <<<<<<<=0 |||||||=0 ========" + "=0 >>>>>>>=0\nok markers=0\n", repr(build_report(clean_agg["results"])))
    check("report_empty_results", build_report([]) == "conflict-marker-page report\nok markers=0\n", repr(build_report([])))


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
    check("app_no_external_script_or_img", "<script src" not in html and "<img" not in html)
    logic = ["scanText", "kindOf", "^<{7,}", "^\\|{7,}", "^>{7,}", SEP, "CONFLICT_OPEN", "CONFLICT_BASE", "CONFLICT_SEP", "CONFLICT_CLOSE", "counts", "findings", "markers=", "addEventListener"]
    check("app_js_logic_strings", [n for n in logic if n not in html] == [], [n for n in logic if n not in html])
    samples = ["<<<<<<< HEAD", "||||||| base", ">>>>>>> feature", "sample-marked", "sample-diff3", "sample-clean", "sample-edge"]
    check("app_sample_text_present", [n for n in samples if n not in html] == [], [n for n in samples if n not in html])
    file_logic = ['type="file"', 'id="files"', "multiple", "FileReader", "readAsText", "handleFiles", 'addEventListener("change"', ".files", "reader.onload", "reader.onerror", "aggregateResults", "renderMany", "file.name"]
    check("app_file_input_logic", [n for n in file_logic if n not in html] == [], [n for n in file_logic if n not in html])
    check("app_file_input_is_local_only", "readAsText(file)" in html and 'getElementById("files")' in html)
    # New trimmed extension: Blob plain-text report download + per-marker counts.
    dl_logic = ["buildReport", "downloadReport", "perFileCounts", "renderPerFileCounts", "new Blob", '"text/plain"', "URL.createObjectURL", "URL.revokeObjectURL", "conflict-marker-report.txt", 'id="download-report"', 'getElementById("download-report")', 'id="per-file-counts"', "lastResults", "a.download", ".click()"]
    check("app_report_download_logic", [n for n in dl_logic if n not in html] == [], [n for n in dl_logic if n not in html])
    check("app_report_uses_last_results", "buildReport(lastResults)" in html and "lastResults = results" in html)
    check("app_per_file_table_headers", all(s in html for s in ("<th>File</th>", "<th>Total</th>", "CONFLICT_OPEN", "CONFLICT_CLOSE")))
    goal = (ROOT / "GOAL.md").read_text(encoding="utf-8")
    check("goal_disclosure_and_app", "HivemindOS agent #632" in goal and "## Goal" in goal and "app/index.html" in goal and "## Out of scope / untested" in goal and "FileReader" in goal and "multi-file" in goal, "GOAL.md missing disclosure/scope/app/multi-file")
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    check("readme_app_usage_and_untested", "app/index.html" in readme and "## Untested parts" in readme and "self_test.py" in readme and "python3 self_test.py" in readme and "FileReader" in readme and "multiple" in readme, "README.md missing usage/untested/file-input")
    r = scan_text(MARKED, source="marked")
    check("app_marked_sample_parity", all(s in html for s in ("<<<<<<< HEAD", ">>>>>>> feature")) and kinds(r) == [(1, "CONFLICT_OPEN"), (3, "CONFLICT_SEP"), (5, "CONFLICT_CLOSE")], kinds(r))


def main():
    check_scanner()
    check_multi_file()
    check_report_and_counts()
    check_app_page()
    print(f"self_test: {len(FAILURES)} failure(s)")
    return 1 if FAILURES else 0


if __name__ == "__main__":
    sys.exit(main())
