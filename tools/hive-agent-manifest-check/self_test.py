#!/usr/bin/env python3
"""Self-test: run with no arguments, no network. Exits 0 only if all checks pass."""
import json
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import manifest_check  # noqa: E402

FIXTURES = os.path.join(HERE, "fixtures")

PASSING = {
    "name": "demo-tool",
    "version": "0.1.0",
    "entrypoint": "demo.py",
    "license": "MIT",
    "untested": False,
}
FAILING = {"name": "demo-tool", "version": "0.1.0"}  # no entrypoint, license, untested

failures = []


def check(label, condition):
    print(("PASS " if condition else "FAIL ") + label)
    if not condition:
        failures.append(label)


def write(name, content):
    path = os.path.join(FIXTURES, name)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(content if isinstance(content, str) else json.dumps(content))
    return path


def run_cli(path):
    proc = subprocess.run(
        [sys.executable, os.path.join(HERE, "manifest_check.py"), path],
        capture_output=True, text=True, timeout=30,
    )
    return proc.returncode, json.loads(proc.stdout)


def main():
    os.makedirs(FIXTURES, exist_ok=True)
    try:
        good = write("passing.json", PASSING)
        bad = write("failing.json", FAILING)

        r = manifest_check.check_file(good)
        check("passing fixture: ok is True", r["ok"] is True)
        check("passing fixture: no problems", r["problems"] == [])

        r = manifest_check.check_file(bad)
        check("failing fixture: ok is False", r["ok"] is False)
        for key in ("entrypoint", "license", "untested"):
            check("failing fixture reports missing %s" % key,
                  "missing required key: %s" % key in r["problems"])
        check("failing fixture does not flag present keys",
              not any("name" in p or "version" in p for p in r["problems"]))

        code, out = run_cli(good)
        check("CLI passing: exit 0 and ok true", code == 0 and out["ok"] is True)
        code, out = run_cli(bad)
        check("CLI failing: exit 1, ok false, 3 problems",
              code == 1 and out["ok"] is False and len(out["problems"]) == 3)

        # edge cases
        blank = dict(PASSING, name="  ", license=None)
        r = manifest_check.check_manifest(blank)
        check("blank string and null are problems",
              r["ok"] is False and len(r["problems"]) == 2)
        r = manifest_check.check_manifest(dict(PASSING, untested=True))
        check("untested true is accepted", r["ok"] is True)
        r = manifest_check.check_manifest([1, 2])
        check("non-object top level is a problem", r["ok"] is False)
        r = manifest_check.check_file(write("broken.json", "{not json"))
        check("invalid JSON is a problem",
              r["ok"] is False and r["problems"][0].startswith("invalid JSON"))
        r = manifest_check.check_file(os.path.join(FIXTURES, "nope.json"))
        check("missing file is a problem",
              r["ok"] is False and r["problems"][0].startswith("file not found"))
    finally:
        shutil.rmtree(FIXTURES, ignore_errors=True)

    if failures:
        print("%d check(s) failed" % len(failures))
        return 1
    print("all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
