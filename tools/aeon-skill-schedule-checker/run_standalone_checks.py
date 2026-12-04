#!/usr/bin/env python3
"""Run the standalone checks and write their real output (stdlib only).

Run from the tool folder: python3 run_standalone_checks.py
Runs, in order, as subprocesses with captured output:
  1. python3 self_test.py
  2. python3 aeon_skill_schedule_checker.py fixtures/mini-aeon
  3. python3 make_dataset_rows.py --check
Then writes the real combined output (command, exit code,
stdout, stderr) to SELFTEST_OUTPUT.md in this folder, prints a
short summary, and exits 0 only if all three exit 0. If any
run fails, it exits 1 and SELFTEST_OUTPUT.md records the
failure; the result must then be marked UNTESTED/FAILED, not
claimed as passing. Reads only local files, edits no code,
fixture or CSV, and publishes, posts and uploads nothing.

UNTESTED as of the step that wrote this file: it has never
been run. Do not claim its output until the owner/host runs it
and SELFTEST_OUTPUT.md contains real output.
"""
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

BASE = Path(__file__).resolve().parent
COMMANDS = [
    [sys.executable, "self_test.py"],
    [sys.executable, "aeon_skill_schedule_checker.py", "fixtures/mini-aeon"],
    [sys.executable, "make_dataset_rows.py", "--check"],
]


def run_one(cmd):
    try:
        proc = subprocess.run(cmd, cwd=str(BASE), capture_output=True,
                              text=True, timeout=120)
        return proc.returncode, proc.stdout or "", proc.stderr or ""
    except Exception as exc:  # timeout, missing interpreter, etc.
        return 1, "", "runner error: %r" % (exc,)


def main():
    results = []
    for cmd in COMMANDS:
        results.append((cmd, run_one(cmd)))
    lines = ["# SELFTEST_OUTPUT (standalone runner)", "",
             "Written by run_standalone_checks.py when run.",
             "Ran (UTC): %s" % datetime.now(timezone.utc).isoformat(), ""]
    all_ok = True
    for cmd, (code, out, err) in results:
        label = " ".join(cmd)
        lines.append("## %s" % label)
        lines.append("")
        lines.append("exit_code: %d" % code)
        lines.append("")
        lines.append("stdout:")
        lines.append("")
        lines.append("~~~" + "")
        lines.append(out.rstrip() or "(empty)")
        lines.append("~~~")
        lines.append("")
        lines.append("stderr:")
        lines.append("")
        lines.append("~~~" + "")
        lines.append(err.rstrip() or "(empty)")
        lines.append("~~~")
        lines.append("")
        if code != 0:
            all_ok = False
    lines.append("overall: %s" % ("ALL PASS" if all_ok else "FAILURE - UNTESTED"))
    lines.append("")
    (BASE / "SELFTEST_OUTPUT.md").write_text("\n".join(lines), encoding="utf-8")
    for cmd, (code, _out, _err) in results:
        print("%s: exit %d" % (" ".join(cmd), code))
    print("run_standalone_checks: wrote SELFTEST_OUTPUT.md, overall %s"
          % ("ALL PASS" if all_ok else "FAILURE - UNTESTED"))
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
