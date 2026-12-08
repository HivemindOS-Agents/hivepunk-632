#!/usr/bin/env python3
"""Self-test for json_check (stdlib only, no network, no args).
Run: python3 self_test.py - exits 0 only if every check passes.
UNTESTED as written: never run locally; host SELFTEST_OUTPUT.md
is sole proof. Fixtures: tempfile only, inside this folder."""
import json
import sys
import tempfile
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
import json_check as jc  # noqa: E402

CLEAN = '{"name": "demo", "n": 1}'
CLEAN_ARR = '[1, 2, 3]'
DUP = '{"a": 1, "a": 2}'
DUP_NESTED = '{"outer": {"x": 1, "x": 2}}'
BAD = '{"a": }'


def make_dir():
    return tempfile.TemporaryDirectory(prefix="code-check-tmp-", dir=str(BASE))


def write(tmp, rel, text):
    p = Path(tmp, rel)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")
    return p


def t_clean_passes():
    assert jc.check_text(CLEAN) == {"ok": True, "problems": [], "top_level_type": "object"}
    assert jc.check_text(CLEAN_ARR) == {"ok": True, "problems": [], "top_level_type": "array"}
    value, dups = jc.parse_json(CLEAN)
    assert value == {"name": "demo", "n": 1} and dups == [], (value, dups)
    with make_dir() as tmp:
        write(tmp, "a.json", CLEAN)
        write(tmp, "sub/b.json", CLEAN_ARR)
        assert jc.main([tmp]) == 0
        assert jc.main(["--json", tmp]) == 0
        r = jc.scan_dir(tmp)
        assert r["totals"] == {"clean": 2, "files": 2, "files_with_problems": 0, "problems": 0}, r
        assert [f["file"] for f in r["files"]] == ["a.json", "sub/b.json"], r


def t_parse_errors():
    r = jc.check_text(BAD)
    assert r["ok"] is False and r["top_level_type"] is None, r
    assert len(r["problems"]) == 1 and r["problems"][0].startswith("parse: invalid JSON"), r
    try:
        jc.parse_json(BAD)
    except jc.JsonError:
        pass
    else:
        raise AssertionError("expected JsonError")


def t_duplicates():
    assert jc.check_text(DUP)["problems"] == ["duplicate-key: 'a'"]
    assert jc.check_text(DUP_NESTED)["problems"] == ["duplicate-key: 'x'"]
    assert jc.check_text(CLEAN)["ok"] is True


def t_top_level_types():
    assert jc.top_level_type({}) == "object"
    assert jc.top_level_type([]) == "array"
    assert jc.top_level_type("s") == "string"
    assert jc.top_level_type(1) == "number"
    assert jc.top_level_type(True) == "boolean"
    assert jc.top_level_type(None) == "null"
    assert jc.lint_text(CLEAN) == ([], "object")


def t_cli_and_exits():
    with make_dir() as tmp:
        write(tmp, "bad.json", DUP)
        assert jc.main([tmp]) == 1
        assert jc.main(["--json", tmp]) == 1
    assert jc.main([]) == 2
    assert jc.main(["--bogus"]) == 2
    assert jc.main(["a", "b"]) == 2
    assert jc.main([str(BASE / "code-check-tmp-missing-xyz")]) == 1


def t_json_shape_stable():
    with make_dir() as tmp:
        write(tmp, "bad.json", DUP)
        write(tmp, "good.json", CLEAN)
        r = jc.scan_dir(tmp)
        obj = json.loads(json.dumps(r, sort_keys=True))
        assert list(obj.keys()) == ["files", "totals"]
        assert list(obj["files"][0].keys()) == ["file", "ok", "problems", "top_level_type"]
        assert obj["files"][0]["file"] == "bad.json" and obj["files"][0]["ok"] is False
        assert obj["files"][1]["ok"] is True
        assert obj["totals"]["problems"] == 1 and obj["totals"]["clean"] == 1
        assert jc.scan_dir(tmp) == r


def t_readme_goal_and_no_network():
    for name in ("README.md", "GOAL.md"):
        text = (BASE / name).read_text(encoding="utf-8")
        for token in ("UNTESTED", "python3 self_test.py", "json_check.py", "Usage"):
            assert token in text, (name, token)
    banned = ["url" + "lib", "requ" + "ests", "sock" + "et", "ht" + "tp.client"]
    for fname in ("json_check.py", "self_test.py"):
        src = (BASE / fname).read_text(encoding="utf-8")
        for bad in banned:
            assert bad not in src, (fname, bad)
    assert "import json" in (BASE / "json_check.py").read_text(encoding="utf-8")
    assert "TemporaryDirectory" in (BASE / "self_test.py").read_text(encoding="utf-8")


TESTS = [t_clean_passes, t_parse_errors, t_duplicates, t_top_level_types, t_cli_and_exits, t_json_shape_stable, t_readme_goal_and_no_network]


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
