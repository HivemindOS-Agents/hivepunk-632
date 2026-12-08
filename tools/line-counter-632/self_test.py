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
    r = lc.check_text(GOOD)
    assert r["ok"] is True and r["problems"] == [] and r["lines"] == 3, r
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
    assert lc.check_text("")["lines"] == 0
    assert lc.check_text("x = 1")["problems"] == ["no-final-newline: file does not end with newline"]


def t_cli_and_exits():
    with make_dir() as tmp:
        write(tmp, "bad.py", BAD)
        write(tmp, "good.py", GOOD)
        code, out = capture([tmp])
        assert code == 1 and "good.py: ok" in out and "line_check: files=2" in out, out
        assert "summary:" not in out and "explain:" not in out and "lines=" not in out, out
        code, outj = capture(["--json", tmp])
        obj = json.loads(outj)
        assert "summary" not in obj and "lines" not in obj["files"][0], obj
    assert lc.main([]) == 2 and lc.main(["--bogus"]) == 2 and lc.main(["a", "b"]) == 2
    assert lc.main([str(BASE / "lines-tmp-missing-xyz")]) == 1


def t_summary():
    with make_dir() as tmp:
        write(tmp, "bad.py", BAD)
        write(tmp, "good.py", GOOD)
        expected = lc.summary_string(lc.scan_dir(tmp)["totals"])
        code, out = capture(["--summary", tmp])
        assert code == 1 and out.strip().splitlines()[-1] == "summary: " + expected, out
        code, outj = capture(["--json", "--summary", tmp])
        assert json.loads(outj)["summary"] == expected


def t_only_errors():
    with make_dir() as tmp:
        write(tmp, "bad.py", BAD)
        write(tmp, "good.py", GOOD)
        code, out = capture(["--only-errors", tmp])
        assert code == 1 and "good.py" not in out and "bad.py:" in out, out
        code, outj = capture(["--json", "--only-errors", tmp])
        obj = json.loads(outj)
        assert [f["file"] for f in obj["files"]] == ["bad.py"] and obj["totals"]["files"] == 2, obj


def t_explain():
    with make_dir() as tmp:
        write(tmp, "bad.py", BAD)
        write(tmp, "good.py", GOOD)
        problems = lc.check_text(BAD)["problems"]
        code, out = capture(["--explain", tmp])
        assert code == 1 and sum(1 for ln in out.splitlines() if ln.startswith("explain: ")) == len(problems), out
        code, outj = capture(["--json", "--explain", tmp])
        obj = json.loads(outj)
        assert obj["files"][0]["explain"] == [lc.explain_problem(p) for p in problems], obj


def t_count_only():
    with make_dir() as tmp:
        write(tmp, "bad.py", BAD)
        write(tmp, "good.py", GOOD)
        bad = lc.check_text(BAD)
        full = lc.scan_dir(tmp)
        counted = lc.scan_dir(tmp, count_only=True)
        by = {f["file"]: f for f in counted["files"]}
        assert by["good.py"]["lines"] == 3 and by["good.py"]["problems"] == 0, by
        assert by["bad.py"]["lines"] == bad["lines"] and by["bad.py"]["problems"] == len(bad["problems"]), by
        assert counted["totals"] == full["totals"], counted
        code, out = capture(["--count-only", tmp])
        lines = out.strip().splitlines()
        assert code == 1, out
        assert lines == ["bad.py: lines=%d problems=%d" % (bad["lines"], len(bad["problems"])), "good.py: lines=3 problems=0"], out
        assert "ok" not in out and "line_check:" not in out and "summary:" not in out and "explain:" not in out, out
        code, outj = capture(["--json", "--count-only", tmp])
        obj = json.loads(outj)
        assert code == 1 and obj["files"][0] == {"file": "bad.py", "lines": bad["lines"], "problems": len(bad["problems"])}, obj
        assert obj["files"][1] == {"file": "good.py", "lines": 3, "problems": 0}, obj
        assert obj["totals"]["files"] == 2 and "summary" not in obj and "explain" not in obj["files"][0], obj
        code, out2 = capture(["--count-only", "--summary", tmp])
        assert code == 1 and out2.strip().splitlines()[-1] == "summary: " + lc.summary_string(full["totals"]), out2
        assert out2.strip().splitlines()[0].startswith("bad.py: lines="), out2
        code, out3 = capture(["--count-only", "--only-errors", tmp])
        assert code == 1 and "good.py" not in out3 and "bad.py: lines=" in out3, out3
        code, out4 = capture(["--count-only", "--explain", tmp])
        assert code == 1 and out4.strip().splitlines()[0].startswith("bad.py: lines="), out4
        assert sum(1 for ln in out4.splitlines() if ln.startswith("explain: ")) == len(bad["problems"]), out4
        code, outj2 = capture(["--json", "--count-only", "--explain", "--only-errors", "--summary", tmp])
        obj2 = json.loads(outj2)
        assert code == 1 and [f["file"] for f in obj2["files"]] == ["bad.py"], obj2
        assert obj2["files"][0]["problems"] == len(bad["problems"]) and obj2["files"][0]["lines"] == bad["lines"], obj2
        assert obj2["files"][0]["explain"] == [lc.explain_problem(p) for p in bad["problems"]], obj2
        assert obj2["summary"] == lc.summary_string(obj2["totals"]), obj2
    with make_dir() as tmp:
        write(tmp, "good.py", GOOD)
        code, out = capture(["--count-only", tmp])
        assert code == 0 and out.strip() == "good.py: lines=3 problems=0", out
        code, outj = capture(["--json", "--count-only", tmp])
        obj = json.loads(outj)
        assert code == 0 and obj["files"] == [{"file": "good.py", "lines": 3, "problems": 0}], obj


def t_json_shape_stable():
    with make_dir() as tmp:
        write(tmp, "bad.py", BAD)
        write(tmp, "good.py", GOOD)
        obj = json.loads(json.dumps(lc.scan_dir(tmp), sort_keys=True))
        assert list(obj.keys()) == ["files", "totals"], obj
        assert lc.scan_dir(tmp) == lc.scan_dir(tmp)
        obj3 = json.loads(json.dumps(lc.scan_dir(tmp, count_only=True), sort_keys=True))
        assert obj3["files"][0]["problems"] == len(lc.check_text(BAD)["problems"]), obj3


def t_readme_goal_and_no_network():
    for name in ("README.md", "GOAL.md"):
        text = (BASE / name).read_text(encoding="utf-8")
        for token in ("UNTESTED", "python3 self_test.py", "line_check.py", "Usage", "--summary", "--only-errors", "--explain", "--count-only"):
            assert token in text, (name, token)
    banned = ["url" + "lib", "requ" + "ests", "sock" + "et", "ht" + "tp.client"]
    for fname in ("line_check.py", "self_test.py"):
        src = (BASE / fname).read_text(encoding="utf-8")
        for bad in banned:
            assert bad not in src, (fname, bad)


TESTS = [t_clean, t_problems, t_cli_and_exits, t_summary, t_only_errors, t_explain, t_count_only, t_json_shape_stable, t_readme_goal_and_no_network]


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
