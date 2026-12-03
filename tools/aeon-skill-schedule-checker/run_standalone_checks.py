#!/usr/bin/env python3
"""Run every no-argument standalone checker/test in this folder.

Stdlib only, no network, publishes/posts nothing. Run alone:

    python3 run_standalone_checks.py [script.py ...]

With no arguments it runs every standalone checker/test that
needs no argument in this folder, each via subprocess with
sys.executable and this folder as the working directory:

    check_card_freshness.py, publish_preflight.py,
    test_check_card_freshness.py, test_check_real_checkout.py,
    test_publish_preflight.py, test_publish_preflight_fixtures.py,
    test_run_standalone_checks.py

Deliberately excluded: self_test.py (the host self-test, not a
standalone script for this runner), check_real_checkout.py
(it needs a checkout-path argument; it is covered through
test_check_real_checkout.py), and the main checker/report/
export scripts. Optional arguments name a subset of the listed
scripts to run instead.

Prints PASS/FAIL per script with its exit code and last output
lines, then a summary. Exit 0 only if every script exits 0;
1 if any script fails; 2 on usage errors or a missing script.

UNTESTED until run; not run by the host self-test, which only
runs self_test.py. No aggregate result is claimed until run.
"""
import subprocess
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent

SCRIPTS = [
    "check_card_freshness.py",
    "publish_preflight.py",
    "test_check_card_freshness.py",
    "test_check_real_checkout.py",
    "test_publish_preflight.py",
    "test_publish_preflight_fixtures.py",
    "test_run_standalone_checks.py",
]

TIMEOUT_SECONDS = 60
TAIL_LINES = 5


def run_one(name):
    """Run one script; return (name, exit_code, tail_lines)."""
    path = BASE / name
    if not path.is_file():
        return name, 2, ["MISSING: %s not found in %s" % (name, BASE)]
    try:
        proc = subprocess.run(
            [sys.executable, name],
            cwd=str(BASE),
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            timeout=TIMEOUT_SECONDS)
    except subprocess.TimeoutExpired:
        return name, 1, ["TIMEOUT after %ds" % TIMEOUT_SECONDS]
    except Exception as exc:
        return name, 1, ["ERROR: %r" % (exc,)]
    output = (proc.stdout or "").strip()
    lines = output.splitlines() if output else []
    return name, proc.returncode, lines[-TAIL_LINES:]


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    names = args if args else list(SCRIPTS)
    unknown = [n for n in names if n not in SCRIPTS]
    if unknown:
        print("usage: python3 run_standalone_checks.py [script.py ...]")
        print("unknown script(s): %s" % ", ".join(unknown))
        print("known scripts: %s" % ", ".join(SCRIPTS))
        return 2
    if not names:
        print("usage: python3 run_standalone_checks.py [script.py ...]")
        return 2
    results = []
    for name in names:
        name, code, tail = run_one(name)
        results.append((name, code))
        status = "PASS" if code == 0 else "FAIL"
        print("%s %s (exit=%d)" % (status, name, code))
        for line in tail:
            print("    | " + line)
    failed = [n for n, c in results if c != 0]
    print("run_standalone_checks: %d script(s), %d failed"
          % (len(results), len(failed)))
    if failed:
        print("failed: %s" % ", ".join(failed))
        return 1
    print("all standalone checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
