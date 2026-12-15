#!/usr/bin/env python3
"""Self-test: imports/runs conflict_marker_page on sample data, compares exact counts."""
import subprocess, sys, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import conflict_marker_page as tool

def check(name, cond):
    print(("PASS " if cond else "FAIL ") + name)
    return bool(cond)

def main():
    ok = True
    marked = tool.scan_text(tool.MARKED_SAMPLE, "marked")
    clean = tool.scan_text(tool.CLEAN_SAMPLE, "clean")
    ok &= check("marked_total_3", marked["total"] == 3 and marked["markerCount"] == 3)
    ok &= check("marked_counts", marked["counts"] == {"CONFLICT_OPEN":1,"CONFLICT_BASE":0,"CONFLICT_SEP":1,"CONFLICT_CLOSE":1})
    ok &= check("marked_status", marked["status"] == "Conflicted" and not marked["ok"])
    ok &= check("clean_total_0", clean["total"] == 0 and clean["status"] == "Clean" and clean["ok"])
    ok &= check("count_markers", tool.count_markers(tool.MARKED_SAMPLE) == 3 and tool.count_markers(tool.CLEAN_SAMPLE) == 0)
    ok &= check("scan_file_name_text", tool.scan_file("x", tool.MARKED_SAMPLE)["total"] == 3)
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "sample.txt"; p.write_text(tool.MARKED_SAMPLE, encoding="utf-8")
        ok &= check("scan_file_path", tool.scan_file(str(p))["total"] == 3)
    r = subprocess.run([sys.executable, "conflict_marker_page.py"], cwd=str(HERE), capture_output=True, text=True)
    ok &= check("main_demo_exit0", r.returncode == 0)
    ok &= check("main_demo_marked_clean", "marked-sample: Conflicted (3 marker(s))" in r.stdout and "clean-sample: Clean (0 marker(s))" in r.stdout)
    html = (HERE / "app" / "index.html").read_text(encoding="utf-8")
    for needle in ("scanText", "countMarkers", "scanFile", "CONFLICT_OPEN", "<<<<<<< HEAD", "per-file-counts", "buildReport", "lastResults"):
        ok &= check("html_" + needle, needle in html)
    if not ok:
        print("self_test: FAILED", file=sys.stderr); return 1
    print("self_test: all checks passed")
    return 0

if __name__ == "__main__":
    sys.exit(main())
