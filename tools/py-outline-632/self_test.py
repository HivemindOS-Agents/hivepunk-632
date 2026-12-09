#!/usr/bin/env python3
"""Self-test for py_outline (stdlib only, no network, no args).
Run: python3 self_test.py - exits 0 only if every check passes.
Self-contained: creates its own fixture tree in a fresh temp dir.
UNTESTED as written: never run locally; host SELFTEST_OUTPUT.md is sole proof."""
import io
import json
import sys
import tempfile
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
import py_outline as po  # noqa: E402


def capture(argv):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = po.main(argv)
    return code, out.getvalue(), err.getvalue()


def make_tree(base):
    (base / "a.py").write_text("def top():\n    def inner():\n        pass\n    return inner\n\nclass Foo:\n    def method(self):\n        pass\n    async def amethod(self):\n        pass\n", encoding="utf-8")
    (base / "b.py").write_text("import os\nVALUE = 1\n", encoding="utf-8")
    (base / "bad.py").write_text("def broken(:\n", encoding="utf-8")
    (base / "c.txt").write_text("def not_python():\n    pass\n", encoding="utf-8")
    (base / "sub").mkdir(exist_ok=True)
    (base / "sub" / "d.pyi").write_text("def stub() -> None: ...\n", encoding="utf-8")


ALL_NAMES = ["top", "top.inner", "Foo", "Foo.method", "Foo.amethod", "stub"]
TOP_NAMES = ["top", "Foo", "stub"]
FUNCTION_NAMES = ["top", "top.inner", "Foo.method", "Foo.amethod", "stub"]
CLASS_NAMES = ["Foo"]
TOP_FUNCTION_NAMES = ["top", "stub"]
TOP_CLASS_NAMES = ["Foo"]


def t_outline():
    with tempfile.TemporaryDirectory(prefix="po-tmp-") as tmp:
        root = Path(tmp); make_tree(root)
        r = po.outline(str(root))
        names = [(d["path"], d["line"], d["kind"], d["name"]) for d in r["definitions"]]
        assert ("a.py", 1, "def", "top") in names, names
        assert ("a.py", 2, "def", "top.inner") in names, names
        assert ("a.py", 6, "class", "Foo") in names, names
        assert ("a.py", 7, "def", "Foo.method") in names, names
        assert ("a.py", 9, "async def", "Foo.amethod") in names, names
        assert ("sub/d.pyi", 1, "def", "stub") in names, names
        assert r["definition_count"] == 6 and r["file_count"] == 2, r
        assert r["files_scanned"] == 4, r  # a,b,bad,d.pyi; .txt excluded
        code, out, _ = capture([str(root)])
        assert code == 0 and out.splitlines()[0] == "a.py:1:def top", out
        assert "c.txt" not in out and "bad.py" not in out, out


def t_ext_and_json():
    with tempfile.TemporaryDirectory(prefix="po-tmp-") as tmp:
        root = Path(tmp); make_tree(root)
        r = po.outline(str(root), exts=(".pyi",))
        assert r["definition_count"] == 1 and r["definitions"][0]["name"] == "stub", r
        code, out, _ = capture([str(root), "--json", "--ext", ".PYI"])
        obj = json.loads(out)
        assert code == 0 and obj["file_count"] == 1 and obj["extensions"] == [".pyi"], obj
        assert list(obj.keys()) == sorted(obj.keys()), obj
        # c.txt contains valid Python, so --ext .txt parses and finds it
        code, out, _ = capture([str(root), "--ext", ".txt"])
        assert code == 0 and out.splitlines() == ["c.txt:1:def not_python"], (code, out)


def t_no_nested_and_names_only():
    with tempfile.TemporaryDirectory(prefix="po-tmp-") as tmp:
        root = Path(tmp); make_tree(root)
        # API + --no-nested text: only dotted-free qualified names
        r = po.outline(str(root), no_nested=True)
        assert [d["name"] for d in r["definitions"]] == TOP_NAMES, r
        assert r["definition_count"] == 3 and r["file_count"] == 2, r
        code, out, _ = capture([str(root), "--no-nested"])
        assert code == 0 and out.splitlines() == ["a.py:1:def top", "a.py:6:class Foo", "sub/d.pyi:1:def stub"], (code, out)
        # --names-only text: bare qualified names, same sorted order
        code, out, _ = capture([str(root), "--names-only"])
        assert code == 0 and out.splitlines() == ALL_NAMES, (code, out)
        # combination
        code, out, _ = capture([str(root), "--no-nested", "--names-only"])
        assert code == 0 and out.splitlines() == TOP_NAMES, (code, out)
        code, out, _ = capture([str(root), "--names-only", "--no-nested", "--json"])
        obj = json.loads(out)
        assert code == 0 and [d["name"] for d in obj["definitions"]] == TOP_NAMES, obj
        assert obj["definition_count"] == 3 and list(obj.keys()) == sorted(obj.keys()), obj
        # --names-only does not change --json shape/content
        code, out, _ = capture([str(root), "--names-only", "--json"])
        obj = json.loads(out)
        assert code == 0 and [d["name"] for d in obj["definitions"]] == ALL_NAMES, obj
        assert set(obj.keys()) == {"extensions", "files_scanned", "file_count", "definition_count", "definitions"}, obj
        # exits unchanged under filters: empty dir -> 1 even with both flags
        (root / "empty").mkdir()
        assert capture([str(root / "empty"), "--no-nested", "--names-only"])[0] == 1
        assert capture([str(root), "--no-nested", "--bogus"])[0] == 2


def t_kind():
    with tempfile.TemporaryDirectory(prefix="po-tmp-") as tmp:
        root = Path(tmp); make_tree(root)
        # default / explicit all: unchanged
        for argv_extra in ([], ["--kind", "all"]):
            assert [d["name"] for d in po.outline(str(root), kind="all")["definitions"]] == ALL_NAMES
            code, out, _ = capture([str(root)] + argv_extra + ["--names-only"])
            assert code == 0 and out.splitlines() == ALL_NAMES, (argv_extra, code, out)
        # function: def + async def, incl. methods/nested, no classes
        r = po.outline(str(root), kind="function")
        assert [d["name"] for d in r["definitions"]] == FUNCTION_NAMES, r
        assert r["definition_count"] == 5 and r["file_count"] == 2, r
        assert all(d["kind"] in ("def", "async def") for d in r["definitions"]), r
        code, out, _ = capture([str(root), "--kind", "function"])
        assert code == 0 and out.splitlines() == ["a.py:1:def top", "a.py:2:def top.inner", "a.py:7:def Foo.method", "a.py:9:async def Foo.amethod", "sub/d.pyi:1:def stub"], (code, out)
        # class: classes only
        r = po.outline(str(root), kind="class")
        assert [d["name"] for d in r["definitions"]] == CLASS_NAMES, r
        assert r["definition_count"] == 1 and r["file_count"] == 1, r
        code, out, _ = capture([str(root), "--kind", "class"])
        assert code == 0 and out.splitlines() == ["a.py:6:class Foo"], (code, out)
        # --json shape unchanged under --kind; counts reflect filter
        code, out, _ = capture([str(root), "--kind", "function", "--json"])
        obj = json.loads(out)
        assert code == 0 and [d["name"] for d in obj["definitions"]] == FUNCTION_NAMES, obj
        assert set(obj.keys()) == {"extensions", "files_scanned", "file_count", "definition_count", "definitions"}, obj
        assert list(obj.keys()) == sorted(obj.keys()) and obj["definition_count"] == 5 and obj["files_scanned"] == 4, obj
        code, out, _ = capture([str(root), "--kind", "class", "--json"])
        obj = json.loads(out)
        assert code == 0 and [d["name"] for d in obj["definitions"]] == CLASS_NAMES and obj["definition_count"] == 1, obj
        # combinations with --no-nested / --names-only (text and JSON)
        cases = [
            (["--kind", "function", "--no-nested"], TOP_FUNCTION_NAMES),
            (["--kind", "class", "--no-nested"], TOP_CLASS_NAMES),
            (["--kind", "function", "--names-only"], FUNCTION_NAMES),
            (["--kind", "class", "--names-only"], CLASS_NAMES),
            (["--kind", "function", "--no-nested", "--names-only"], TOP_FUNCTION_NAMES),
            (["--kind", "class", "--no-nested", "--names-only"], TOP_CLASS_NAMES),
            (["--kind", "all", "--no-nested", "--names-only"], TOP_NAMES),
        ]
        for extra, expected in cases:
            code, out, _ = capture([str(root)] + extra)
            assert code == 0 and out.splitlines() == expected, (extra, code, out)
            code, out, _ = capture([str(root)] + extra + ["--json"])
            obj = json.loads(out)
            assert code == 0 and [d["name"] for d in obj["definitions"]] == expected, (extra, code, obj)
        # case-insensitive kind value
        code, out, _ = capture([str(root), "--kind", "CLASS", "--names-only"])
        assert code == 0 and out.splitlines() == CLASS_NAMES, (code, out)
        # bad usage -> 2: invalid kind, missing value, values that look like flags
        assert capture([str(root), "--kind", "bogus"])[0] == 2
        assert capture([str(root), "--kind"])[0] == 2
        assert capture([str(root), "--kind", "function", "--kind"])[0] == 2
        try:
            po.outline(str(root), kind="bogus"); raise AssertionError("expected ValueError")
        except ValueError:
            pass


def t_kind_exit_based_on_filtered():
    with tempfile.TemporaryDirectory(prefix="po-tmp-") as tmp:
        root = Path(tmp)
        (root / "only_class.py").write_text("class Solo:\n    pass\n", encoding="utf-8")
        (root / "only_func.py").write_text("def solo():\n    pass\n", encoding="utf-8")
        # filtered-out-only trees exit 1, matching kind exits 0
        assert capture([str(root / "only_class.py").parent, "--kind", "function", "--ext", ".py"])[0] == 0  # both files present here
        sub = root / "c"; sub.mkdir()
        (sub / "k.py").write_text("class Solo:\n    pass\n", encoding="utf-8")
        assert capture([str(sub), "--kind", "function"])[0] == 1
        assert capture([str(sub), "--kind", "class"])[0] == 0
        assert capture([str(sub), "--kind", "all"])[0] == 0
        assert capture([str(sub), "--kind", "class", "--no-nested", "--names-only"])[0] == 0
        sub2 = root / "f"; sub2.mkdir()
        (sub2 / "k.py").write_text("def solo():\n    pass\n", encoding="utf-8")
        assert capture([str(sub2), "--kind", "class"])[0] == 1
        assert capture([str(sub2), "--kind", "function"])[0] == 0


def t_none_and_exits():
    with tempfile.TemporaryDirectory(prefix="po-tmp-") as tmp:
        root = Path(tmp); make_tree(root)
        (root / "empty").mkdir()
        assert capture([str(root / "empty")])[0] == 1
        assert capture([])[0] == 2
        assert capture([str(root), "extra"])[0] == 2
        assert capture([str(root), "--bogus"])[0] == 2
        assert capture([str(root / "missing")])[0] == 2
        assert capture([str(root), "--ext", "py"])[0] == 2
        assert capture([str(root), "--ext"])[0] == 2


def t_readme_and_no_network():
    text = (BASE / "README.md").read_text(encoding="utf-8")
    assert text.startswith("# py-outline-632"), text[:80]
    for token in ("UNTESTED", "python3 self_test.py", "py_outline.py", "Exit codes", "--no-nested", "--names-only", "--kind", "function", "class"):
        assert token in text, token
    banned = ["url" + "lib", "requ" + "ests", "sock" + "et", "ht" + "tp.client"]
    for fname in ("py_outline.py", "self_test.py"):
        src = (BASE / fname).read_text(encoding="utf-8")
        for bad in banned:
            assert bad not in src, (fname, bad)


TESTS = [t_outline, t_ext_and_json, t_no_nested_and_names_only, t_kind, t_kind_exit_based_on_filtered, t_none_and_exits, t_readme_and_no_network]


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
