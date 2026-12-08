#!/usr/bin/env python3
"""Self-test for py_check (stdlib only, no network, no args).
Run: python3 self_test.py - exits 0 only if every check passes.
UNTESTED as written: never run locally; host SELFTEST_OUTPUT.md
is sole proof. Fixtures: tempfile only, inside this folder."""
import json
import sys
import tempfile
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
import py_check as pc  # noqa: E402

CLEAN = '"""Example."""\n\ndef main():\n    return 0\n\nif __name__ == "__main__":\n    raise SystemExit(main())\n'
CLEAN2 = 'class Widget:\n    def run(self):\n        return 1\n'
DUP = 'def run():\n    pass\n\ndef run():\n    pass\n'
DUP_CLASS = 'class A:\n    pass\n\nclass A:\n    pass\n'
BAD = 'def broken(:\n'
TAB = 'def f():\n\treturn 1\n'
LONG = 'x = "' + 'a' * 130 + '"\n'


def make_dir():
    return tempfile.TemporaryDirectory(prefix="mt-py-tmp-", dir=str(BASE))


def write(tmp, rel, text):
    p = Path(tmp, rel)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")
    return p


def t_clean_passes():
    for text in (CLEAN, CLEAN2, ""):
        r = pc.check_text(text)
        assert r == {"ok": True, "problems": [], "top_level_type": "module"}, (text, r)
    tree = pc.parse_py(CLEAN)
    assert [n.name for n in tree.body if hasattr(n, "name")] == ["main"], tree
    with make_dir() as tmp:
        write(tmp, "a.py", CLEAN)
        write(tmp, "sub/b.py", CLEAN2)
        assert pc.main([tmp]) == 0
        assert pc.main(["--json", tmp]) == 0
        r = pc.scan_dir(tmp)
        assert r["totals"] == {"clean": 2, "files": 2, "files_with_problems": 0, "problems": 0}, r
        assert [f["file"] for f in r["files"]] == ["a.py", "sub/b.py"], r


def t_parse_errors():
    r = pc.check_text(BAD)
    assert r["ok"] is False and r["top_level_type"] == "module", r
    assert len(r["problems"]) == 1 and r["problems"][0].startswith("parse: invalid Python"), r
    try:
        pc.parse_py(BAD)
    except pc.PyError:
        pass
    else:
        raise AssertionError("expected PyError")


def t_duplicates_and_style():
    assert pc.check_text(DUP)["problems"] == ["duplicate-definition: 'run'"]
    assert pc.check_text(DUP_CLASS)["problems"] == ["duplicate-definition: 'A'"]
    assert pc.check_text(TAB)["problems"] == ["tabs: tab character found"]
    long_r = pc.check_text(LONG)
    assert len(long_r["problems"]) == 1 and long_r["problems"][0].startswith("long-line: line 1"), long_r
    assert pc.check_text(CLEAN2)["ok"] is True


def t_top_level_types():
    assert pc.top_level_type({}) == "object"
    assert pc.top_level_type([]) == "array"
    assert pc.top_level_type("s") == "string"
    assert pc.top_level_type(1) == "number"
    assert pc.top_level_type(True) == "boolean"
    assert pc.top_level_type(None) == "null"
    assert pc.lint_text(CLEAN) == ([], "module")


def t_cli_and_exits():
    with make_dir() as tmp:
        write(tmp, "bad.py", DUP)
        assert pc.main([tmp]) == 1
        assert pc.main(["--json", tmp]) == 1
    assert pc.main([]) == 2
    assert pc.main(["--bogus"]) == 2
    assert pc.main(["a", "b"]) == 2
    assert pc.main([str(BASE / "mt-py-tmp-missing-xyz")]) == 1


def t_json_shape_stable():
    with make_dir() as tmp:
        write(tmp, "bad.py", DUP)
        write(tmp, "good.py", CLEAN)
        r = pc.scan_dir(tmp)
        obj = json.loads(json.dumps(r, sort_keys=True))
        assert list(obj.keys()) == ["files", "totals"]
        assert list(obj["files"][0].keys()) == ["file", "ok", "problems", "top_level_type"]
        assert obj["files"][0]["file"] == "bad.py" and obj["files"][0]["ok"] is False
        assert obj["files"][1]["ok"] is True
        assert obj["totals"]["problems"] == 1 and obj["totals"]["clean"] == 1
        assert pc.scan_dir(tmp) == r


def t_readme_goal_and_no_network():
    for name in ("README.md", "GOAL.md"):
        text = (BASE / name).read_text(encoding="utf-8")
        for token in ("UNTESTED", "python3 self_test.py", "py_check.py", "Usage"):
            assert token in text, (name, token)
    banned = ["url" + "lib", "requ" + "ests", "sock" + "et", "ht" + "tp.client"]
    for fname in ("py_check.py", "self_test.py"):
        src = (BASE / fname).read_text(encoding="utf-8")
        for bad in banned:
            assert bad not in src, (fname, bad)
    assert "import ast" in (BASE / "py_check.py").read_text(encoding="utf-8")
    assert "TemporaryDirectory" in (BASE / "self_test.py").read_text(encoding="utf-8")


TESTS = [t_clean_passes, t_parse_errors, t_duplicates_and_style, t_top_level_types, t_cli_and_exits, t_json_shape_stable, t_readme_goal_and_no_network]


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
