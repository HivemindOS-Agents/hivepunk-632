#!/usr/bin/env python3
"""Self-test for byok_v1_repro (stdlib only, no network, no args).
Run: python3 self_test.py -- exits 0 only if every check passes.
UNTESTED as written: host SELFTEST_OUTPUT.md is sole proof."""
import io
import json
import sys
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
import byok_v1_repro as r  # noqa: E402


def capture(argv):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = r.main(argv)
    return code, out.getvalue(), err.getvalue()


def t_bug_reproduced():
    rows = {row["base"]: row for row in r.run_cases()}
    row = rows["https://api.example.com/v1"]
    assert row["settings_test_url"] == "https://api.example.com/v1/models", row
    assert row["runtime_buggy_url"] == "https://api.example.com/chat/completions", row
    assert row["bug_dropped_version"] is True, row
    row = rows["https://api.example.com/v1/"]
    assert row["runtime_buggy_url"] == "https://api.example.com/chat/completions", row
    row = rows["https://proxy.example.com/prefix/v1"]
    assert row["runtime_buggy_url"] == "https://proxy.example.com/prefix/chat/completions", row
    assert row["settings_test_url"] == "https://proxy.example.com/prefix/v1/models", row


def t_fix_agrees():
    for row in r.run_cases():
        assert row["fix_agrees"] is True, row
        assert row["runtime_fixed_url"] == row["expected_chat_url"], row
    assert r.fixed_base("https://api.example.com") == "https://api.example.com/v1"
    assert r.fixed_base("https://api.example.com/v2/") == "https://api.example.com/v2"
    assert r.fixed_runtime_url("https://api.example.com/v1") == "https://api.example.com/v1/chat/completions"


def t_cli():
    code, out, _ = capture([])
    assert code == 0 and "/v1 DROPPED" in out and "bug reproduced: True" in out, (code, out)
    code, out, _ = capture(["--json"])
    data = json.loads(out)
    assert code == 0 and data["bug_reproduced"] and data["fix_agrees_all"], (code, out)
    assert len(data["cases"]) == len(r.CASES), data
    code, _, err = capture(["--bogus"])
    assert code == 2 and "usage" in err, (code, err)


def t_custom_base_and_versions():
    code, out, _ = capture(["--base", "https://api.example.com/v3", "--json"])
    data = json.loads(out)
    assert code == 0 and len(data["cases"]) == 1 and data["fix_agrees_all"], (code, out)
    assert data["cases"][0]["runtime_fixed_url"] == "https://api.example.com/v3/chat/completions", data
    assert r.fixed_base("https://api.example.com/v1beta") == "https://api.example.com/v1beta"
    assert r.fixed_base("https://api.example.com/v10/") == "https://api.example.com/v10"
    code, out, _ = capture(["--base=https://x.example.com/v2", "--base", "https://y.example.com", "--json"])
    data = json.loads(out)
    assert code == 0 and len(data["cases"]) == 2 and data["fix_agrees_all"], (code, out)
    code, _, err = capture(["--base"])
    assert code == 2 and "usage" in err, (code, err)
    code, _, err = capture(["--base="])
    assert code == 2 and "usage" in err, (code, err)


def t_endpoint_bases():
    assert r.fixed_base("https://api.example.com/v1/chat/completions") == "https://api.example.com/v1"
    assert r.fixed_base("https://api.example.com/chat/completions") == "https://api.example.com/v1"
    assert r.fixed_base("https://api.example.com/v2/models") == "https://api.example.com/v2"
    assert r.settings_test_url("https://api.example.com/v1/chat/completions") == "https://api.example.com/v1/models"
    assert r.settings_test_url("https://api.example.com/models") == "https://api.example.com/v1/models"
    assert r.buggy_runtime_url("https://api.example.com/v1/chat/completions") == "https://api.example.com/chat/completions"
    assert r.fixed_runtime_url("https://api.example.com/v1/models") == "https://api.example.com/v1/chat/completions"
    code, out, _ = capture(["--base", "https://api.example.com/v1/models", "--json"])
    data = json.loads(out)
    assert code == 0 and data["cases"][0]["runtime_fixed_url"] == "https://api.example.com/v1/chat/completions", (code, out)


def t_docs_and_patch():
    text = (BASE / "README.md").read_text(encoding="utf-8")
    assert "UNTESTED" in text
    for token in ("byok_v1_repro.py", "--json", "draft_fix.patch", "self_test.py", "9847", "--base"):
        assert token in text, token
    patch = (BASE / "draft_fix.patch").read_text(encoding="utf-8")
    assert "normalizeBaseUrl" in patch and "/v1" in patch
    src = (BASE / "byok_v1_repro.py").read_text(encoding="utf-8")
    for token in ("urllib", "requests", "socket", "http.client"):
        assert token not in src.replace("no network", ""), token


TESTS = [t_bug_reproduced, t_fix_agrees, t_cli, t_custom_base_and_versions, t_endpoint_bases, t_docs_and_patch]


def main():
    failed = 0
    for t in TESTS:
        try:
            t(); print("PASS " + t.__name__.replace("t_", "", 1))
        except Exception as exc:
            failed += 1; print("FAIL %s: %r" % (t.__name__, exc))
    print("self_test: %d check(s), %d failed" % (len(TESTS), failed))
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
