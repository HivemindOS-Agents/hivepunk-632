#!/usr/bin/env python3
"""Self-test for schedule_check (stdlib only, no network, no args).
Run: python3 self_test.py - exits 0 only if every check passes.
UNTESTED as written: never run locally; host SELFTEST_OUTPUT.md is sole proof.
Pinned fixtures are literals below; temp files only inside this folder."""
import io
import json
import sys
import tempfile
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
import schedule_check as sc  # noqa: E402

# Pinned fixtures: (label, data, expected_codes, expected_suggested_order)
PASS = ["monday-only", "daily", "heartbeat"]
PASS_OBJ = [{"name": "mon-report", "days": ["monday"]}, {"name": "daily", "kind": "daily"}, {"name": "heartbeat", "kind": "heartbeat"}]
SHADOWED = ["daily", "monday-only", "heartbeat"]
HB_NOT_LAST = ["monday-only", "heartbeat", "daily"]
DUPLICATE = ["daily", "daily", "heartbeat"]
DUP_HB = ["monday-only", "daily", "heartbeat", "heartbeat"]
NO_HB_PASS = [{"name": "fri-x", "kind": "day-specific"}, {"name": "daily", "kind": "daily"}]
MULTI_SHADOW = ["daily", "tuesday-only", "monday-only", "heartbeat"]


def codes(result):
    return [i["code"] for i in result["issues"]]


def capture(argv, stdin_text=None):
    out, err = io.StringIO(), io.StringIO()
    old = sys.stdin
    if stdin_text is not None:
        sys.stdin = io.StringIO(stdin_text)
    try:
        with redirect_stdout(out), redirect_stderr(err):
            code = sc.main(argv)
    finally:
        sys.stdin = old
    return code, out.getvalue(), err.getvalue()


def t_pass():
    r = sc.check_data(PASS)
    assert r["ok"] is True and r["issues"] == [], r
    assert r["order"] == PASS and r["suggested_order"] == PASS, r
    assert r["kinds"] == ["day-specific", "daily", "heartbeat"], r
    r2 = sc.check_data(PASS_OBJ)
    assert r2["ok"] is True and r2["kinds"] == ["day-specific", "daily", "heartbeat"], r2
    r3 = sc.check_data(NO_HB_PASS)
    assert r3["ok"] is True, r3
    r4 = sc.check_data({"skills": PASS})
    assert r4["ok"] is True, r4
    code, out, _ = capture(["--names", "monday-only,daily,heartbeat"])
    assert code == 0 and out.strip() == "OK: monday-only -> daily -> heartbeat", out
    code, out, _ = capture(["--json", "--names", "monday-only,daily,heartbeat"])
    obj = json.loads(out)
    assert code == 0 and obj["ok"] is True and obj["issues"] == [], obj


def t_shadowed():
    r = sc.check_data(SHADOWED)
    assert r["ok"] is False and codes(r) == ["shadowed"], r
    issue = r["issues"][0]
    assert issue["skill"] == "monday-only" and issue["shadowed_by"] == "daily" and issue["by_index"] == 0, issue
    assert r["suggested_order"] == ["monday-only", "daily", "heartbeat"], r
    r2 = sc.check_data(MULTI_SHADOW)
    assert codes(r2) == ["shadowed", "shadowed"], r2
    assert [i["skill"] for i in r2["issues"]] == ["tuesday-only", "monday-only"], r2
    code, out, _ = capture(["--names", "daily,monday-only,heartbeat"])
    assert code == 1 and "FAIL shadowed" in out and "expected: monday-only -> daily -> heartbeat" in out, out
    code, out, _ = capture(["--json", "--names", "daily,monday-only,heartbeat"])
    obj = json.loads(out)
    assert code == 1 and obj["ok"] is False and obj["issues"][0]["code"] == "shadowed", obj


def t_heartbeat_not_last():
    r = sc.check_data(HB_NOT_LAST)
    assert r["ok"] is False and codes(r) == ["heartbeat_not_last"], r
    issue = r["issues"][0]
    assert issue["skill"] == "heartbeat" and issue["index"] == 1 and issue["after"] == ["daily"], issue
    assert r["suggested_order"] == ["monday-only", "daily", "heartbeat"], r
    code, out, _ = capture(["--names", "monday-only,heartbeat,daily"])
    assert code == 1 and "heartbeat_not_last" in out, out


def t_duplicate():
    r = sc.check_data(DUPLICATE)
    assert r["ok"] is False and codes(r) == ["duplicate"], r
    assert r["issues"][0]["skill"] == "daily" and r["issues"][0]["first_index"] == 0, r
    r2 = sc.check_data(DUP_HB)
    assert "duplicate" in codes(r2) and "duplicate_heartbeat" in codes(r2), r2
    assert "heartbeat_not_last" in codes(r2), r2  # first heartbeat is not last
    r3 = sc.check_data(["Daily", "daily", "heartbeat"])
    assert "duplicate" in codes(r3), r3  # case-insensitive name match
    code, out, _ = capture(["--names", "daily,daily,heartbeat"])
    assert code == 1 and "FAIL duplicate" in out, out


def t_file_and_stdin():
    with tempfile.TemporaryDirectory(prefix="sched-tmp-", dir=str(BASE)) as tmp:
        p = Path(tmp, "schedule.json")
        p.write_text(json.dumps(SHADOWED), encoding="utf-8")
        code, out, _ = capture([str(p)])
        assert code == 1 and "shadowed" in out, out
        p.write_text(json.dumps(PASS_OBJ), encoding="utf-8")
        code, out, _ = capture(["--json", str(p)])
        assert code == 0 and json.loads(out)["ok"] is True, out
        p.write_text("{not json", encoding="utf-8")
        code, _, err = capture([str(p)])
        assert code == 2 and "error" in err, err
    code, out, _ = capture(["-"], stdin_text=json.dumps(PASS))
    assert code == 0 and out.startswith("OK:"), out
    code, _, err = capture(["-"], stdin_text="[]")
    assert code == 2 and "error" in err, err


def t_bad_usage():
    assert capture([])[0] == 2
    assert capture(["--names"])[0] == 2
    assert capture(["--names", ""])[0] == 2
    assert capture(["--names", "daily,,heartbeat"])[0] == 2
    assert capture(["a", "b"])[0] == 2
    assert capture([str(BASE / "sched-tmp-missing-xyz.json")])[0] == 2
    assert capture(["--bogus"])[0] == 2
    for bad in ([], [""], [123], [{"kind": "daily"}], "daily", None):
        try:
            sc.check_data(bad)
            raise AssertionError("accepted bad input %r" % (bad,))
        except ValueError:
            pass


def t_readme_and_no_network():
    text = (BASE / "README.md").read_text(encoding="utf-8")
    lines = text.splitlines()
    disclosure = "Unofficial. Made by an AI agent (HivePunk #632, HivemindOS). Not affiliated with or endorsed by Aeon."
    assert lines and lines[0].startswith("# "), lines[:2]
    assert len(lines) > 1 and lines[1] == disclosure, lines[:2]
    agent_app = json.loads((BASE / "agent-app.json").read_text(encoding="utf-8"))
    assert agent_app == {"thirdParty": "Aeon"}, agent_app
    for token in ("UNTESTED", "python3 self_test.py", "schedule_check.py", "Usage"):
        assert token in text, token
    banned = ["url" + "lib", "requ" + "ests", "sock" + "et", "ht" + "tp.client"]
    for fname in ("schedule_check.py", "self_test.py"):
        src = (BASE / fname).read_text(encoding="utf-8")
        for bad in banned:
            assert bad not in src, (fname, bad)


TESTS = [t_pass, t_shadowed, t_heartbeat_not_last, t_duplicate, t_file_and_stdin, t_bad_usage, t_readme_and_no_network]


def main():
    failed = 0
    for t in TESTS:
        try:
            t()
            print("PASS " + t.__name__.replace("t_", "", 1))
        except Exception as exc:
            failed += 1
            print("FAIL %s: %r" % (t.__name__, exc))
    print("self_test: %d check(s), %d failed" % (len(TESTS), failed))
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
