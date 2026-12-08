#!/usr/bin/env python3
"""Self-test for json_check (stdlib only, no network, no args).
Run: python3 self_test.py - exits 0 only if every check passes.
UNTESTED as written: never run locally; host SELFTEST_OUTPUT.md is sole proof.
Fixtures: tempfile only, inside this folder.
"""
import io
import json
import sys
import tempfile
from contextlib import redirect_stdout
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
import json_check as jc  # noqa: E402

CLEAN_OBJ = '{"name": "example", "values": [1, 2], "nested": {"a": true, "b": null}}'
CLEAN_ARR = '["one", 2, [3, 4], {"k": "v"}]'
DUPLICATE = '{"a": 1, "a": 2, "b": {"x": 1, "x": 2}, "c": {"y": 1, "y": 2}}'
BAD = '{"a": [1, 2}'


def make_dir():
    return tempfile.TemporaryDirectory(prefix="code-check-tmp-", dir=str(BASE))


def write(tmp, rel, text):
    p = Path(tmp, rel)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")
    return p


def capture(argv):
    buf = io.StringIO()
    with redirect_stdout(buf):
        code = jc.main(argv)
    return code, buf.getvalue()


def t_clean_passes():
    for text, top in [(CLEAN_OBJ, "object"), (CLEAN_ARR, "array")]:
        r = jc.check_text(text)
        assert r == {"ok": True, "problems": [], "top_level_type": top}, (text, r)
    with make_dir() as tmp:
        write(tmp, "data.json", CLEAN_OBJ)
        write(tmp, "sub/list.json", CLEAN_ARR)
        assert jc.main([tmp]) == 0
        assert jc.main(["--json", tmp]) == 0
        result = jc.scan_dir(tmp)
        assert result["totals"] == {"clean": 2, "files": 2, "files_with_problems": 0, "problems": 0}, result
        assert [f["file"] for f in result["files"]] == ["data.json", "sub/list.json"]


def t_parse_and_duplicates():
    r = jc.check_text(BAD)
    assert r["ok"] is False and r["top_level_type"] is None, r
    assert len(r["problems"]) == 1 and r["problems"][0].startswith("parse:"), r
    r = jc.check_text(DUPLICATE)
    assert r["problems"] == ["duplicate-key: 'a'", "duplicate-key: 'b'", "duplicate-key: 'x'", "duplicate-key: 'y'"] or set(r["problems"]) == {"duplicate-key: 'a'", "duplicate-key: 'x'", "duplicate-key: 'y'"}, r
    assert jc.top_level_type(True) == "boolean"
    assert jc.top_level_type(1) == "number"
    assert jc.check_text('"hi"')["top_level_type"] == "string"
    assert jc.check_text('null')["top_level_type"] == "null"


def t_explain_opt_in():
    assert jc.explain_problem("duplicate-key: 'a'").startswith("duplicate-key:")
    assert "last value" in jc.explain_problem("duplicate-key: 'a'")
    assert jc.explain_problem("parse: invalid JSON (JSONDecodeError)").startswith("parse:")
    with make_dir() as tmp:
        write(tmp, "bad.json", DUPLICATE)
        write(tmp, "good.json", CLEAN_OBJ)
        code, out_default = capture([tmp])
        assert code == 1 and "explain:" not in out_default, out_default
        res_default = jc.scan_dir(tmp)
        assert "explanations" not in res_default["files"][0], res_default
        code, out = capture(["--explain", tmp])
        assert code == 1, out
        lines = [l for l in out.splitlines() if l.startswith("explain: ")]
        assert len(lines) == len(res_default["files"][0]["problems"]), out
        code, outj = capture(["--json", "--explain", tmp])
        assert code == 1, outj
        obj = json.loads(outj)
        bad = [f for f in obj["files"] if f["file"] == "bad.json"][0]
        assert bad["explanations"] and len(bad["explanations"]) == len(bad["problems"]), obj
        code, outj2 = capture(["--json", tmp])
        obj2 = json.loads(outj2)
        assert all("explanations" not in f for f in obj2["files"]), obj2
        with make_dir() as tmp2:
            write(tmp2, "good.json", CLEAN_OBJ)
            code, out_clean = capture(["--explain", tmp2])
            assert code == 0 and "explain:" not in out_clean, out_clean


def t_only_errors():
    with make_dir() as tmp:
        write(tmp, "bad.json", DUPLICATE)
        write(tmp, "good.json", CLEAN_OBJ)
        code, out_default = capture([tmp])
        assert code == 1 and "good.json: ok" in out_default, out_default
        code, out = capture(["--only-errors", tmp])
        assert code == 1, out
        assert "good.json" not in out, out
        assert "bad.json" in out, out
        assert "json_check: files=2" in out, out
        code, outj = capture(["--json", "--only-errors", tmp])
        assert code == 1, outj
        obj = json.loads(outj)
        assert [f["file"] for f in obj["files"]] == ["bad.json"], obj
        assert obj["totals"]["files"] == 2 and obj["totals"]["clean"] == 1, obj
        assert obj["totals"]["problems"] >= 1, obj
        code, outj2 = capture(["--json", "--only-errors", "--explain", tmp])
        obj2 = json.loads(outj2)
        assert [f["file"] for f in obj2["files"]] == ["bad.json"] and obj2["files"][0]["explanations"], obj2
        result = jc.scan_dir(tmp, only_errors=True)
        assert [f["file"] for f in result["files"]] == ["bad.json"], result
        assert jc.scan_dir(tmp)["totals"] == jc.scan_dir(tmp, only_errors=True)["totals"]
    with make_dir() as tmp:
        write(tmp, "good.json", CLEAN_OBJ)
        code, out = capture(["--only-errors", tmp])
        assert code == 0 and "good.json" not in out, out
        code, outj = capture(["--json", "--only-errors", tmp])
        assert code == 0, outj
        obj = json.loads(outj)
        assert obj["files"] == [] and obj["totals"]["clean"] == 1, obj


def t_summary():
    with make_dir() as tmp:
        write(tmp, "bad.json", DUPLICATE)
        write(tmp, "good.json", CLEAN_OBJ)
        code, out_default = capture([tmp])
        assert code == 1 and "summary:" not in out_default, out_default
        res_default = jc.scan_dir(tmp)
        assert "summary" not in res_default, res_default
        assert jc.scan_dir(tmp, summary=True)["summary"] == jc.format_summary(res_default["totals"])
        code, out = capture(["--summary", tmp])
        assert code == 1, out
        lines = [l for l in out.splitlines() if l.startswith("summary: ")]
        assert len(lines) == 1, out
        assert out.rstrip().endswith(lines[0]), out
        assert lines[0] == "summary: " + jc.format_summary(res_default["totals"]), out
        assert "files=2" in lines[0] and "clean=1" in lines[0] and "files_with_problems=1" in lines[0], lines[0]
        code, outj = capture(["--json", "--summary", tmp])
        assert code == 1, outj
        obj = json.loads(outj)
        assert obj["summary"] == jc.format_summary(obj["totals"]), obj
        assert set(obj.keys()) == {"files", "totals", "summary"}, obj
        code, outj2 = capture(["--json", tmp])
        obj2 = json.loads(outj2)
        assert "summary" not in obj2, obj2
        code, outj3 = capture(["--json", "--summary", "--only-errors", "--explain", tmp])
        obj3 = json.loads(outj3)
        assert [f["file"] for f in obj3["files"]] == ["bad.json"] and obj3["files"][0]["explanations"] and obj3["summary"], obj3
        assert obj3["totals"]["files"] == 2, obj3
        code, out2 = capture(["--summary", "--only-errors", tmp])
        assert code == 1 and "good.json" not in out2 and out2.rstrip().endswith(jc.format_summary(obj3["totals"])), out2
    with make_dir() as tmp:
        write(tmp, "good.json", CLEAN_OBJ)
        code, out = capture(["--summary", tmp])
        assert code == 0 and out.rstrip().endswith("summary: files=1 clean=1 files_with_problems=0 problems=0"), out
        code, outj = capture(["--json", "--summary", tmp])
        assert code == 0 and json.loads(outj)["summary"] == "files=1 clean=1 files_with_problems=0 problems=0", outj


def t_cli_and_exits():
    with make_dir() as tmp:
        write(tmp, "bad.json", DUPLICATE)
        assert jc.main([tmp]) == 1
        assert jc.main(["--json", tmp]) == 1
        assert jc.main(["--explain", tmp]) == 1
        assert jc.main(["--only-errors", tmp]) == 1
        assert jc.main(["--json", "--only-errors", tmp]) == 1
        assert jc.main(["--summary", tmp]) == 1
        assert jc.main(["--json", "--summary", tmp]) == 1
    assert jc.main([]) == 2
    assert jc.main(["--bogus"]) == 2
    assert jc.main(["a", "b"]) == 2
    assert jc.main([str(BASE / "code-check-tmp-missing-xyz")]) == 1


def t_json_shape_stable():
    with make_dir() as tmp:
        write(tmp, "bad.json", DUPLICATE)
        write(tmp, "good.json", CLEAN_OBJ)
        result = jc.scan_dir(tmp)
        obj = json.loads(json.dumps(result, sort_keys=True))
        assert list(obj.keys()) == ["files", "totals"]
        assert list(obj["files"][0].keys()) == ["file", "ok", "problems", "top_level_type"]
        assert obj["totals"]["problems"] >= 1 and obj["totals"]["clean"] == 1
        assert jc.scan_dir(tmp) == result


def t_readme_goal_and_no_network():
    for name in ("README.md", "GOAL.md"):
        text = (BASE / name).read_text(encoding="utf-8")
        for token in ("UNTESTED", "python3 self_test.py", "json_check.py", "Usage", "--explain", "--only-errors", "--summary"):
            assert token in text, (name, token)
    banned = ["url" + "lib", "requ" + "ests", "sock" + "et", "ht" + "tp.client"]
    for fname in ("json_check.py", "self_test.py"):
        src = (BASE / fname).read_text(encoding="utf-8")
        for bad in banned:
            assert bad not in src, (fname, bad)
    assert "TemporaryDirectory" in (BASE / "self_test.py").read_text(encoding="utf-8")


TESTS = [t_clean_passes, t_parse_and_duplicates, t_explain_opt_in, t_only_errors, t_summary, t_cli_and_exits, t_json_shape_stable, t_readme_goal_and_no_network]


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
