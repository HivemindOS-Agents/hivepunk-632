#!/usr/bin/env python3
"""Self-test for regex_grep (stdlib only, no network, no args).
Run: python3 self_test.py - exits 0 only if every check passes.
Self-contained: creates its own fixture tree (including a.py with
'def check_found():') in a fresh temp dir and searches that explicit
dir; never depends on cwd or files outside the tool folder.
UNTESTED as written: never run locally; host SELFTEST_OUTPUT.md is sole proof."""
import io
import json
import sys
import tempfile
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
import regex_grep as rg  # noqa: E402


def capture(argv):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = rg.main(argv)
    return code, out.getvalue(), err.getvalue()


def make_tree(base):
    (base / "a.py").write_text("def check_found():\n    return 1\nERROR = 'x'\ndef other():\n    pass\n", encoding="utf-8")
    (base / "b.md").write_text("# Title\nTODO fix this\nerror here\n", encoding="utf-8")
    (base / "c.txt").write_text("check_one and check_two\nnothing\n", encoding="utf-8")
    (base / "d.log").write_text("check_one in log\n", encoding="utf-8")
    (base / "sub").mkdir(exist_ok=True)
    (base / "sub" / "e.py").write_text("import os\ncheck_value = 2\n", encoding="utf-8")


def t_found():
    with tempfile.TemporaryDirectory(prefix="rg-tmp-") as tmp:
        root = Path(tmp); make_tree(root)
        assert "def check_found" in (root / "a.py").read_text(encoding="utf-8")
        r = rg.search(str(root), r"def\s+check_")
        assert r["match_count"] == 1 and r["file_count"] == 1 and r["matches"][0]["path"] == "a.py" and r["matches"][0]["line"] == 1, r
        code, out, _ = capture([str(root), "check_found"])
        assert code == 0 and "a.py:1:def check_found():" in out, out
        code, out, _ = capture([str(root), "check_one"])
        assert code == 0 and "c.txt:1:" in out and "a.py" not in out, out
        assert "d.log" not in out, out  # .log not in default extensions
        r2 = rg.search(str(root), "ERROR", ignore_case=True)
        assert r2["match_count"] == 2 and r2["ignore_case"] is True, r2


def t_none_and_exits():
    with tempfile.TemporaryDirectory(prefix="rg-tmp-") as tmp:
        root = Path(tmp); make_tree(root)
        r = rg.search(str(root), "zzz_no_match_xyz")
        assert r["match_count"] == 0 and r["matches"] == [], r
        assert capture([str(root), "zzz_no_match_xyz"])[0] == 1
        assert capture([str(root)])[0] == 2
        assert capture([str(root), "x", "extra"])[0] == 2
        assert capture([str(root), "x", "--bogus"])[0] == 2
        assert capture([str(root / "missing"), "x"])[0] == 2
        assert capture([str(root), "["])[0] == 2  # invalid regex
        assert capture([str(root), "x", "--max", "abc"])[0] == 2
        assert capture([str(root), "x", "--max", "0"])[0] == 2
        assert capture([str(root), "x", "--ext", "py"])[0] == 2


def t_ext_max_count():
    with tempfile.TemporaryDirectory(prefix="rg-tmp-") as tmp:
        root = Path(tmp); make_tree(root)
        r = rg.search(str(root), "check", exts=(".py",))
        assert all(m["path"].endswith(".py") for m in r["matches"]), r
        assert r["counts"] == {"a.py": 1, "sub/e.py": 1}, r
        assert r["match_count"] == 2 and r["file_count"] == 2, r
        r2 = rg.search(str(root), "check", max_results=1)
        assert r2["match_count"] == 1 and r2["truncated"] is True, r2
        code, out, _ = capture([str(root), "check", "--count-only", "--ext", ".py"])
        assert code == 0 and out.strip().splitlines() == ["a.py: matches=1", "sub/e.py: matches=1"], out


def t_json_shape():
    with tempfile.TemporaryDirectory(prefix="rg-tmp-") as tmp:
        root = Path(tmp); make_tree(root)
        code, out, _ = capture([str(root), "TODO|FIXME", "--json"])
        obj = json.loads(out)
        assert code == 0 and obj["match_count"] == 1 and obj["matches"][0]["path"] == "b.md", obj
        assert obj["truncated"] is False and obj["file_count"] == 1, obj
        assert keys_sorted(out), out


def keys_sorted(text):
    return list(json.loads(text).keys()) == sorted(json.loads(text).keys())


def t_readme_and_no_network():
    text = (BASE / "README.md").read_text(encoding="utf-8")
    assert text.startswith("# regex-grep-632"), text[:80]
    for token in ("UNTESTED", "python3 self_test.py", "regex_grep.py", "Exit codes"):
        assert token in text, token
    banned = ["url" + "lib", "requ" + "ests", "sock" + "et", "ht" + "tp.client"]
    for fname in ("regex_grep.py", "self_test.py"):
        src = (BASE / fname).read_text(encoding="utf-8")
        for bad in banned:
            assert bad not in src, (fname, bad)


TESTS = [t_found, t_none_and_exits, t_ext_max_count, t_json_shape, t_readme_and_no_network]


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
