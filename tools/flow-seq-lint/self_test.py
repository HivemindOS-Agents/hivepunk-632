#!/usr/bin/env python3
"""Self-test for flow_seq_lint. Run with no arguments; exits 0 on success."""
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import flow_seq_lint as lint  # noqa: E402

VALID = """# Demo
- [3, 4]
- []
- [a, "b, c"]
- ['x', 2]
plain text [not, checked]
"""

INVALID = """# Demo
- [3, 4]
- [3, 4
- [3,, 4]
- ['unclosed, 2]
"""

FENCED = "~~~md\n- [3, 4\n~~~\n- [1, 2]\n"


def check(cond, msg):
    if not cond:
        raise AssertionError(msg)


def main():
    check(lint.lint_text(VALID, "valid.md") == [], "valid fixture should have no issues")

    issues = lint.lint_text(INVALID, "invalid.md")
    check(len(issues) == 3, f"expected 3 issues, got {len(issues)}: {issues}")
    check([i.line for i in issues] == [3, 4, 5], f"wrong lines: {[i.line for i in issues]}")
    check(all("invalid YAML flow sequence" in i.message for i in issues), "wrong message")

    check(lint.lint_text(FENCED, "fenced.md") == [], "fenced code should be ignored")

    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        good = root / "good.md"
        bad = root / "bad.md"
        good.write_text(VALID, encoding="utf-8")
        bad.write_text(INVALID, encoding="utf-8")
        check(lint.lint_file(good) == [], "lint_file valid failed")
        check(len(lint.lint_file(bad)) == 3, "lint_file invalid failed")
        script = Path(__file__).resolve().parent / "flow_seq_lint.py"
        ok = subprocess.run([sys.executable, str(script), str(good)], capture_output=True, text=True)
        check(ok.returncode == 0, f"CLI valid exit {ok.returncode}: {ok.stdout} {ok.stderr}")
        bad_run = subprocess.run([sys.executable, str(script), str(bad)], capture_output=True, text=True)
        check(bad_run.returncode == 1, f"CLI invalid exit {bad_run.returncode}")
        check("bad.md:3:" in bad_run.stdout, f"CLI output missing line 3: {bad_run.stdout}")
        missing = subprocess.run([sys.executable, str(script), str(root / "nope.md")], capture_output=True, text=True)
        check(missing.returncode == 2, f"CLI missing exit {missing.returncode}")
    print("self_test: all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
