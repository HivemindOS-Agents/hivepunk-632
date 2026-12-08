#!/usr/bin/env python3
"""Self-test for line_check (stdlib only, no network, no args).
Run: python3 self_test.py - exits 0 only if every check passes.
UNTESTED as written: never run locally; host SELFTEST_OUTPUT.md is sole proof.
Fixtures: tempfile only, inside this folder."""
import io
import json
import sys
import tempfile
from contextlib import redirect_stdout
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
import line_check as lc  # noqa: E402

GOOD = "# Example\n\nx = 1\n"
BAD = "x = 1   \n# TODO fix this\n\ty = 2\n" + "z = 3" + "y" * 110


def make_dir():
    return tempfile.TemporaryDirectory(prefix="lines-tmp-", dir=str(BASE))


def write(tmp, rel, text):
    p = Path(tmp, rel)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")
    return p


def capture(argv):
    buf = io.StringIO()
    with redirect_stdout(buf):
        code = lc.main(argv)
    return code, buf.getvalue()


def t_clean():
    assert lc.check_text(GOOD) == {"ok": True, "problems": []}
    assert lc.check_text("x = 1\n")["ok"] is True
    with make_dir() as tmp:
        write(tmp, "a.py", GOOD)
        write(tmp, "sub/b.py", GOOD)
        assert lc.main([tmp]) == 0
        assert lc.main(["--json", tmp]) == 0
        result = lc.scan_dir(tmp)
        assert result["totals"] == {"clean": 2, "files": 2, "files_with_problems": 0, "problems": 0}, result
        assert [f["file"] for f in result["files"]] == ["a.py", "sub/b.py"]


def t_problems():
    r = lc.check_text(BAD)
    assert r["ok"] is False, r
    assert any(p.startswith("trailing-whitespace:") for p in r["problems"]), r
    assert any(p.startswith("todo-marker:") for p in r["problems"]), r
    assert any(p.startswith("tab-indent:") for p in r["problems"]), r
    assert any(p.startswith("long-line:") for p in r["problems"]), r
    assert any(p.startswith("no-final-newline:") for p in r["problems"]), r
    assert r["problems"] == sorted(r["problems"]), r
    assert lc.check_text("") == {"ok": False, "problems": ["empty: file has no content"]}
    assert lc.check_text("   \n")["ok"] is False
    assert lc.check_text("x = 1")["problems"] == ["no-final-newline: file does not end with newline"]
    assert lc.check_text("x = 1\t\n")["problems"] == ["trailing-whitespace: line 1"]


def t_cli_and_exits():
    with make_dir() as tmp:
        write(tmp, "bad.py", BAD)
        write(tmp, "good.py", GOOD)
        assert lc.main([tmp]) == 1
        assert lc.main(["--json", tmp]) == 1
        code, out = capture([tmp])
        assert code == 1 and "good.py: ok" in out and "bad.py:" in out and "line_check: files=2" in out, out
        assert "summary:" not in out, out
        assert "explain:" not in out, out
        code, outj = capture(["--json", tmp])
        obj = json.loads(outj)
        assert "summary" not in obj, obj
        assert "explain" not in obj["files"][0], obj
        assert obj["totals"]["clean"] == 1 and obj["totals"]["files_with_problems"] == 1, obj
    assert lc.main([]) == 2
    assert lc.main(["--bogus"]) == 2
    assert lc.main(["a", "b"]) == 2
    assert lc.main([str(BASE / "lines-tmp-missing-xyz")]) == 1


def t_summary():
    with make_dir() as tmp:
        write(tmp, "bad.py", BAD)
        write(tmp, "good.py", GOOD)
        expected = lc.summary_string(lc.scan_dir(tmp)["totals"])
        assert expected == "files=2 clean=1 files_with_problems=1 problems=%d" % lc.scan_dir(tmp)["totals"]["problems"], expected
        code, out = capture(["--summary", tmp])
        assert code == 1, out
        lines = out.strip().splitlines()
        assert lines[-1] == "summary: " + expected, out
        assert lines[-2] == "line_check: " + expected, out
        code, outj = capture(["--json", "--summary", tmp])
        obj = json.loads(outj)
        assert code == 1, obj
        assert obj["summary"] == expected, obj
        assert obj["totals"]["clean"] == 1, obj
        result = lc.scan_dir(tmp, summary=True)
        assert result["summary"] == expected, result
        assert "summary" not in lc.scan_dir(tmp), lc.scan_dir(tmp)
    with make_dir() as tmp:
        write(tmp, "good.py", GOOD)
        code, out = capture(["--summary", tmp])
        assert code == 0 and out.strip().splitlines()[-1] == "summary: files=1 clean=1 files_with_problems=0 problems=0", out


def t_only_errors():
    with make_dir() as tmp:
        write(tmp, "bad.py", BAD)
        write(tmp, "good.py", GOOD)
        full = lc.scan_dir(tmp)
        filtered = lc.scan_dir(tmp, only_errors=True)
        assert [f["file"] for f in filtered["files"]] == ["bad.py"], filtered
        assert filtered["totals"] == full["totals"], (filtered, full)
        code, out = capture(["--only-errors", tmp])
        assert code == 1 and "good.py" not in out and "bad.py:" in out, out
        assert "summary:" not in out, out
        code, outj = capture(["--json", "--only-errors", tmp])
        obj = json.loads(outj)
        assert code == 1 and [f["file"] for f in obj["files"]] == ["bad.py"], obj
        assert obj["totals"]["files"] == 2 and obj["totals"]["clean"] == 1, obj
        assert "summary" not in obj, obj
        code, out2 = capture(["--only-errors", "--summary", tmp])
        lines = out2.strip().splitlines()
        assert code == 1 and "good.py" not in out2 and lines[-1].startswith("summary: files=2"), out2
        code, outj2 = capture(["--json", "--only-errors", "--summary", tmp])
        obj2 = json.loads(outj2)
        assert code == 1 and [f["file"] for f in obj2["files"]] == ["bad.py"] and obj2["summary"] == lc.summary_string(obj2["totals"]), obj2
    with make_dir() as tmp:
        write(tmp, "good.py", GOOD)
        code, out = capture(["--only-errors", tmp])
        assert code == 0 and "good.py" not in out and "line_check: files=1 clean=1" in out, out
        code, outj = capture(["--json", "--only-errors", tmp])
        obj = json.loads(outj)
        assert code == 0 and obj["files"] == [] and obj["totals"]["clean"] == 1, obj


def t_explain():
    with make_dir() as tmp:
        write(tmp, "bad.py", BAD)
        write(tmp, "good.py", GOOD)
        problems = lc.check_text(BAD)["problems"]
        result = lc.scan_dir(tmp, explain=True)
        by_file = {f["file"]: f for f in result["files"]}
        assert by_file["bad.py"]["explain"] == [lc.explain_problem(p) for p in problems], by_file
        assert len(by_file["bad.py"]["explain"]) == len(problems) >= 1
        assert all(e and not e.startswith("problem: ") for e in by_file["bad.py"]["explain"]), by_file
        assert by_file["good.py"]["explain"] == [], by_file
        assert "explain" not in lc.scan_dir(tmp)["files"][0]
        code, out = capture(["--explain", tmp])
        lines = out.strip().splitlines()
        assert code == 1, out
        n_explain = sum(1 for ln in lines if ln.startswith("explain: "))
        assert n_explain == len(problems), out
        bad_idx = next(i for i, ln in enumerate(lines) if ln.startswith("bad.py:"))
        following = lines[bad_idx + 1: bad_idx + 1 + len(problems)]
        assert following == ["explain: " + lc.explain_problem(p) for p in problems], out
        assert "good.py: ok" in out and not any(ln.startswith("explain:") for ln in lines if "good.py" in ln), out
        code, outj = capture(["--json", "--explain", tmp])
        obj = json.loads(outj)
        assert code == 1 and obj["files"][0]["explain"] == [lc.explain_problem(p) for p in problems], obj
        assert obj["files"][1]["explain"] == [] and "summary" not in obj, obj
        code, out2 = capture(["--explain", "--only-errors", "--summary", tmp])
        assert code == 1 and "good.py" not in out2 and out2.strip().splitlines()[-1].startswith("summary: files=2"), out2
        assert sum(1 for ln in out2.splitlines() if ln.startswith("explain: ")) == len(problems), out2
        code, outj2 = capture(["--json", "--explain", "--only-errors", "--summary", tmp])
        obj2 = json.loads(outj2)
        assert code == 1 and [f["file"] for f in obj2["files"]] == ["bad.py"], obj2
        assert obj2["files"][0]["explain"] == [lc.explain_problem(p) for p in problems], obj2
        assert obj2["summary"] == lc.summary_string(obj2["totals"]), obj2
    with make_dir() as tmp:
        write(tmp, "good.py", GOOD)
        code, out = capture(["--explain", tmp])
        assert code == 0 and "explain:" not in out and "good.py: ok" in out, out
        code, outj = capture(["--json", "--explain", tmp])
        obj = json.loads(outj)
        assert code == 0 and obj["files"][0]["explain"] == [], obj
    assert lc.explain_problem("empty: file has no content").startswith("empty: ")
    assert lc.explain_problem("mystery: x").startswith("problem: ")


def t_json_shape_stable():
    with make_dir() as tmp:
        write(tmp, "bad.py", BAD)
        write(tmp, "good.py", GOOD)
        result = lc.scan_dir(tmp)
        obj = json.loads(json.dumps(result, sort_keys=True))
        assert list(obj.keys()) == ["files", "totals"], obj
        assert list(obj["files"][0].keys()) == ["file", "ok", "problems"], obj
        assert obj["files"][0]["file"] == "bad.py" and obj["files"][0]["ok"] is False
        assert obj["totals"]["problems"] >= 1 and obj["totals"]["clean"] == 1
        assert lc.scan_dir(tmp) == result
        obj2 = json.loads(json.dumps(lc.scan_dir(tmp, summary=True), sort_keys=True))
        assert list(obj2.keys()) == ["files", "summary", "totals"], obj2
        obj3 = json.loads(json.dumps(lc.scan_dir(tmp, explain=True), sort_keys=True))
        assert list(obj3["files"][0].keys()) == ["explain", "file", "ok", "problems"], obj3


def t_readme_goal_and_no_network():
    for name in ("README.md", "GOAL.md"):
        text = (BASE / name).read_text(encoding="utf-8")
        for token in ("UNTESTED", "python3 self_test.py", "line_check.py", "Usage", "--summary", "--only-errors", "--explain"):
            assert token in text, (name, token)
    banned = ["url" + "lib", "requ" + "ests", "sock" + "et", "ht" + "tp.client"]
    for fname in ("line_check.py", "self_test.py"):
        src = (BASE / fname).read_text(encoding="utf-8")
        for bad in banned:
            assert bad not in src, (fname, bad)
    assert "TemporaryDirectory" in (BASE / "self_test.py").read_text(encoding="utf-8")


TESTS = [t_clean, t_problems, t_cli_and_exits, t_summary, t_only_errors, t_explain, t_json_shape_stable, t_readme_goal_and_no_network]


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
