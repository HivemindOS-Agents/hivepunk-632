#!/usr/bin/env python3
"""Self-test for code_search (stdlib only, no network, no args).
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
import code_search as cs  # noqa: E402

A = "x = search_value\ny = Search_Value\nz = 1\n"
B = "w = search_value + 1\n"
C = "q = 42\n"


def make_dir():
    return tempfile.TemporaryDirectory(prefix="search-tmp-", dir=str(BASE))


def write(tmp, rel, text):
    p = Path(tmp, rel)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")
    return p


def capture(argv):
    buf = io.StringIO()
    with redirect_stdout(buf):
        code = cs.main(argv)
    return code, buf.getvalue()


def fixture(tmp):
    write(tmp, "a.py", A)
    write(tmp, "sub/b.py", B)
    write(tmp, "c.py", C)
    write(tmp, "note.txt", "search_value in txt\n")


def t_found():
    with make_dir() as tmp:
        fixture(tmp)
        result = cs.search_dir(tmp, "search_value")
        assert result["totals"] == {"files_searched": 3, "files_with_matches": 2, "matches": 2}, result
        assert result["matches"] == [{"file": "a.py", "line": 1, "text": "x = search_value"}, {"file": "sub/b.py", "line": 1, "text": "w = search_value + 1"}], result
        assert "summary" not in result and "context" not in result["matches"][0] and "truncated" not in result
        code, out = capture([tmp, "search_value"])
        assert code == 0 and "a.py:1: x = search_value" in out and "txt" not in out, out
        assert "summary:" not in out and "matches=" not in out, out
        code, outj = capture(["--json", tmp, "search_value"])
        obj = json.loads(outj)
        assert code == 0 and obj["matches"][0]["line"] == 1 and "summary" not in obj and "truncated" not in obj, obj
    with make_dir() as tmp:
        fixture(tmp)
        result = cs.search_dir(tmp, "Search_Value", ignore_case=True)
        assert result["totals"]["matches"] == 3, result
        sensitive = cs.search_dir(tmp, "Search_Value")
        assert sensitive["totals"]["matches"] == 1, sensitive
        assert sensitive["matches"] == [{"file": "a.py", "line": 2, "text": "y = Search_Value"}], sensitive
        code, out = capture(["--ignore-case", tmp, "SEARCH_VALUE"])
        assert code == 0 and out.count(":") >= 3, out


def t_none_and_exits():
    with make_dir() as tmp:
        fixture(tmp)
        code, out = capture([tmp, "absent_xyz"])
        assert code == 1 and out == "", (code, out)
        code, outj = capture(["--json", tmp, "absent_xyz"])
        assert code == 1 and json.loads(outj)["matches"] == [], outj
    assert cs.main([]) == 2 and cs.main(["onlydir"]) == 2 and cs.main(["a", "b", "c"]) == 2
    assert cs.main([str(BASE / "search-tmp-missing-xyz"), "q"]) == 1
    assert cs.main(["--context"]) == 2 and cs.main(["--context", "x", "d", "q"]) == 2 and cs.main(["--context", "-1", "d", "q"]) == 2
    assert cs.main(["--max-results"]) == 2 and cs.main(["--max-results", "x", "d", "q"]) == 2 and cs.main(["--max-results", "-1", "d", "q"]) == 2 and cs.main(["--max-results", "1.5", "d", "q"]) == 2


def t_count_only_files_summary():
    with make_dir() as tmp:
        fixture(tmp)
        full = cs.search_dir(tmp, "search_value")
        counted = cs.search_dir(tmp, "search_value", count=True)
        assert counted["matches"] == [{"file": "a.py", "count": 1}, {"file": "sub/b.py", "count": 1}], counted
        assert counted["totals"] == full["totals"]
        code, out = capture(["--count", tmp, "search_value"])
        assert code == 0 and out.strip().splitlines() == ["a.py: matches=1", "sub/b.py: matches=1"], out
        assert ":1:" not in out and "summary:" not in out, out
        code, out = capture(["--only-files", tmp, "search_value"])
        assert code == 0 and out.strip().splitlines() == ["a.py", "sub/b.py"], out
        code, out = capture(["--summary", tmp, "search_value"])
        assert code == 0 and out.strip().splitlines()[-1] == "summary: " + cs.summary_string(full["totals"]), out
        code, outj = capture(["--json", "--count", "--only-files", "--summary", tmp, "search_value"])
        obj = json.loads(outj)
        assert code == 0 and obj["matches"] == [{"count": 1, "file": "a.py"}, {"count": 1, "file": "sub/b.py"}], obj
        assert obj["summary"] == cs.summary_string(obj["totals"]) and obj["totals"]["files_searched"] == 3, obj
        code, out = capture(["--count", "--summary", tmp, "absent_xyz"])
        assert code == 1 and out.strip() == "summary: files_searched=3 files_with_matches=0 matches=0", out
    with make_dir() as tmp:
        write(tmp, "only.py", C)
        code, out = capture(["--count", tmp, "q"])
        assert code == 0 and out.strip() == "only.py: matches=1", out


def t_context():
    with make_dir() as tmp:
        write(tmp, "f.py", "before1\nbefore2\nneedle_line\nafter1\nafter2\n")
        write(tmp, "g.py", "other\n")
        result = cs.search_dir(tmp, "needle_line", context=1)
        assert result["totals"]["matches"] == 1, result
        assert result["matches"][0]["context"] == [{"line": 2, "text": "before2"}, {"line": 3, "text": "needle_line"}, {"line": 4, "text": "after1"}], result
        code, out = capture(["--context", "1", tmp, "needle_line"])
        assert code == 0 and out.strip().splitlines() == ["f.py:2: before2", "f.py:3: needle_line", "f.py:4: after1"], out
        code, out = capture(["--context", "2", tmp, "needle_line"])
        assert code == 0 and out.strip().splitlines() == ["f.py:1: before1", "f.py:2: before2", "f.py:3: needle_line", "f.py:4: after1", "f.py:5: after2"], out
        code, out = capture(["--context", "0", tmp, "needle_line"])
        assert code == 0 and out.strip() == "f.py:3: needle_line", out
        code, outj = capture(["--json", "--context", "1", tmp, "needle_line"])
        obj = json.loads(outj)
        assert code == 0 and obj["matches"][0]["context"][0] == {"line": 2, "text": "before2"}, obj
        code, out = capture(["--context", "1", "--summary", tmp, "needle_line"])
        assert code == 0 and out.strip().splitlines()[-1].startswith("summary: files_searched=2"), out
        code, out = capture(["--context", "1", "--count", tmp, "needle_line"])
        assert code == 0 and out.strip() == "f.py: matches=1", out
        code, out = capture(["--context", "1", "--only-files", tmp, "needle_line"])
        assert code == 0 and out.strip() == "f.py", out
        code, out = capture(["--context", "1", "--ignore-case", tmp, "NEEDLE_LINE"])
        assert code == 0 and "f.py:3: needle_line" in out, out
        code, out = capture(["--context", "1", tmp, "absent_xyz"])
        assert code == 1 and out == "", (code, out)
        code, out = capture([tmp, "needle_line"])
        assert code == 0 and out.strip() == "f.py:3: needle_line", out


def t_max_results():
    with make_dir() as tmp:
        fixture(tmp)
        full = cs.search_dir(tmp, "search_value")
        assert full["totals"]["matches"] == 2
        limited = cs.search_dir(tmp, "search_value", max_results=1)
        assert limited["matches"] == full["matches"][:1] and limited["truncated"] is True and limited["totals"] == full["totals"], limited
        exact = cs.search_dir(tmp, "search_value", max_results=2)
        assert exact["matches"] == full["matches"] and exact["truncated"] is False, exact
        zero = cs.search_dir(tmp, "search_value", max_results=0)
        assert zero["matches"] == [] and zero["truncated"] is True and zero["totals"]["matches"] == 2, zero
        code, out = capture(["--max-results", "1", tmp, "search_value"])
        assert code == 0 and out.strip() == "a.py:1: x = search_value", out
        code, outj = capture(["--json", "--max-results", "1", tmp, "search_value"])
        obj = json.loads(outj)
        assert code == 0 and len(obj["matches"]) == 1 and obj["truncated"] is True and obj["totals"]["matches"] == 2, obj
        code, outj = capture(["--json", "--max-results", "5", tmp, "search_value"])
        obj = json.loads(outj)
        assert code == 0 and len(obj["matches"]) == 2 and obj["truncated"] is False, obj
        code, outj = capture(["--json", "--max-results", "0", tmp, "search_value"])
        obj = json.loads(outj)
        assert code == 0 and obj["matches"] == [] and obj["truncated"] is True, obj
        code, out = capture(["--max-results", "1", "--summary", tmp, "search_value"])
        assert code == 0 and out.strip().splitlines() == ["a.py:1: x = search_value", "summary: files_searched=3 files_with_matches=2 matches=2"], out
        code, out = capture(["--max-results", "1", "--count", tmp, "search_value"])
        assert code == 0 and out.strip() == "a.py: matches=1", out
        code, out = capture(["--max-results", "1", "--only-files", tmp, "search_value"])
        assert code == 0 and out.strip() == "a.py", out
        code, outj = capture(["--json", "--max-results", "1", "--count", "--summary", tmp, "search_value"])
        obj = json.loads(outj)
        assert code == 0 and obj["matches"] == [{"count": 1, "file": "a.py"}] and obj["truncated"] is True and obj["summary"] == cs.summary_string(obj["totals"]), obj
        code, out = capture(["--max-results", "2", "--ignore-case", tmp, "SEARCH_VALUE"])
        assert code == 0 and len(out.strip().splitlines()) == 2 and "a.py:1:" in out, out
        code, out = capture(["--max-results", "1", tmp, "absent_xyz"])
        assert code == 1 and out == "", (code, out)
        code, outj = capture(["--json", "--max-results", "1", tmp, "absent_xyz"])
        obj = json.loads(outj)
        assert code == 1 and obj["matches"] == [] and obj["truncated"] is False, obj
    with make_dir() as tmp:
        write(tmp, "f.py", "before1\nbefore2\nneedle_line\nafter1\nafter2\nneedle_line\nafter3\n")
        code, out = capture(["--context", "1", "--max-results", "1", tmp, "needle_line"])
        assert code == 0 and out.strip().splitlines() == ["f.py:2: before2", "f.py:3: needle_line", "f.py:4: after1"], out
        code, outj = capture(["--json", "--context", "1", "--max-results", "1", tmp, "needle_line"])
        obj = json.loads(outj)
        assert code == 0 and len(obj["matches"]) == 1 and obj["truncated"] is True and obj["matches"][0]["context"][0] == {"line": 2, "text": "before2"}, obj
        code, out = capture([tmp, "needle_line"])
        assert code == 0 and len(out.strip().splitlines()) == 2, out


def t_json_shape_stable():
    with make_dir() as tmp:
        fixture(tmp)
        assert cs.search_dir(tmp, "search_value") == cs.search_dir(tmp, "search_value")
        obj = json.loads(json.dumps(cs.search_dir(tmp, "search_value", summary=True), sort_keys=True))
        assert list(obj.keys()) == ["matches", "summary", "totals"], obj
        obj = json.loads(json.dumps(cs.search_dir(tmp, "search_value", max_results=1), sort_keys=True))
        assert list(obj.keys()) == ["matches", "totals", "truncated"], obj


def t_readme_goal_and_no_network():
    for name in ("README.md", "GOAL.md"):
        text = (BASE / name).read_text(encoding="utf-8")
        for token in ("UNTESTED", "python3 self_test.py", "code_search.py", "Usage", "--count", "--only-files", "--summary", "--context", "--max-results"):
            assert token in text, (name, token)
    banned = ["url" + "lib", "requ" + "ests", "sock" + "et", "ht" + "tp.client"]
    for fname in ("code_search.py", "self_test.py"):
        src = (BASE / fname).read_text(encoding="utf-8")
        for bad in banned:
            assert bad not in src, (fname, bad)


TESTS = [t_found, t_none_and_exits, t_count_only_files_summary, t_context, t_max_results, t_json_shape_stable, t_readme_goal_and_no_network]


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
