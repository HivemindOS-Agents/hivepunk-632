#!/usr/bin/env python3
"""Offline self-test for mt_code_conflict_lint. Temp fixtures, no network."""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from mt_code_conflict_lint import scan_paths, scan_text  # noqa: E402

FAILURES = []


def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + ((" :: " + str(detail)) if detail and not ok else ""))
    if not ok:
        FAILURES.append(name)


def kinds(r):
    return [(f["line"], f["kind"]) for f in r["findings"]]


def run_cli(args, stdin_text=None):
    return subprocess.run([sys.executable, str(ROOT / "mt_code_conflict_lint.py")] + args,
                          capture_output=True, text=True, input=stdin_text)


def main():
    clean = "x = 1\nprint(x)\n"
    marked = "<<<<<<< HEAD\ny = 2\n=======\ny = 3\n>>>>>>> feature\n"
    diff3 = "<<<<<<< HEAD\n||||||| base\ny = 1\n=======\ny = 3\n>>>>>>> feature\n"
    edge = "<<<<<< six\n======== eight equals\n====== six equals\n <<<<<<< indented\na <<<<<<< midline\n"
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        (td / "clean.py").write_text(clean, encoding="utf-8")
        (td / "marked.py").write_text(marked, encoding="utf-8")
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
        res = scan_paths([td / "marked.py", td / "clean.py"])
        check("scan_paths", not res[0]["ok"] and res[1]["ok"], res)
        p = run_cli([str(td / "clean.py")])
        check("cli_clean_exit0", p.returncode == 0 and "ok " in p.stdout and "markers=0" in p.stdout, (p.returncode, p.stdout, p.stderr))
        p = run_cli([str(td / "marked.py")])
        check("cli_marked_exit1", p.returncode == 1 and "CONFLICT_OPEN" in p.stdout and "markers=3" in p.stdout, (p.returncode, p.stdout))
        p = run_cli(["--json", str(td / "marked.py")])
        try:
            payload = json.loads(p.stdout)
            ok = p.returncode == 1 and payload["ok"] is False and payload["total"] == 3 and payload["counts"]["CONFLICT_SEP"] == 1
        except Exception:
            ok = False
        check("cli_json_marked", ok, p.stdout)
        p = run_cli(["-"], stdin_text="<<<<<<< HEAD\n")
        check("cli_stdin_marked", p.returncode == 1 and "CONFLICT_OPEN" in p.stdout, (p.returncode, p.stdout))
        p = run_cli(["-"], stdin_text="x = 1\n")
        check("cli_stdin_clean", p.returncode == 0, (p.returncode, p.stdout))
        p = run_cli([str(td / "missing.py")])
        check("cli_missing_exit1", p.returncode == 1 and "io-error" in p.stdout, (p.returncode, p.stdout))
        p = run_cli([])
        check("cli_no_args_exit2", p.returncode == 2, (p.returncode, p.stdout, p.stderr))
    goal = (ROOT / "GOAL.md").read_text(encoding="utf-8")
    check("goal_disclosure", "HivemindOS agent #632" in goal and "## Goal" in goal and "## Out of scope / untested" in goal, "GOAL.md missing disclosure/scope")
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    check("readme_usage_untested", "python3 mt_code_conflict_lint.py" in readme and "## Untested parts" in readme and "self_test.py" in readme, "README.md missing usage/untested")
    print(f"self_test: {len(FAILURES)} failure(s)")
    return 1 if FAILURES else 0


if __name__ == "__main__":
    sys.exit(main())
