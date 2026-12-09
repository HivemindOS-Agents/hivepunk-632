#!/usr/bin/env python3
"""Self-test for py_outline (stdlib only, no network, no args).
Run: python3 self_test.py -- exits 0 only if every check passes.
UNTESTED as written: host SELFTEST_OUTPUT.md is sole proof."""
import io
import json
import sys
import tempfile
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
import py_outline as po  # noqa: E402

SAMPLE = '''import os\nimport sys as system\n\nCONST = 1\n\n\nclass Widget:\n    def method(self):\n        def inner():\n            pass\n        return inner\n\n\ndef top():\n    def nested():\n        secret_body_text\n    return nested\n'''


def capture(argv):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = po.main(argv)
    return code, out.getvalue(), err.getvalue()


def t_outline():
    entries = po.outline_source(SAMPLE, filename="s.py")
    got = [(e["kind"], e["name"]) for e in entries]
    assert ("import", "os") in got and ("import", "system") in got, got
    assert ("assign", "CONST") in got, got
    assert ("class", "Widget") in got, got
    assert ("def", "top") in got, got
    lines = {e["name"]: e["line"] for e in entries}
    assert lines["Widget"] == 7 and lines["top"] == 13, lines


def t_ext_and_json():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "a.py").write_text(SAMPLE, encoding="utf-8")
        (root / "b.txt").write_text("def hidden(): pass\n", encoding="utf-8")
        code, out, _ = capture([str(root), "--json"])
        assert code == 0, (code, out)
        data = json.loads(out)
        assert isinstance(data, list) and data, data
        assert all(e["file"].endswith("a.py") for e in data), data
        assert {"file", "name", "kind", "line"} <= set(data[0]), data[0]
        assert not any(e["name"] == "hidden" for e in data), data
        code, out, _ = capture([str(root), "--ext", ".txt", "--json"])
        assert code == 0 and json.loads(out)[0]["name"] == "hidden", (code, out)


def t_no_nested_and_names_only():
    entries = po.outline_source(SAMPLE, filename="s.py")
    names = [e["name"] for e in entries]
    assert "nested" not in names and "inner" not in names and "method" not in names, names
    assert "secret_body_text" not in "\n".join(names)
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp) / "s.py"; p.write_text(SAMPLE, encoding="utf-8")
        code, out, _ = capture([str(p), "--nested"])
        assert code == 0 and "nested" in out and "method" in out, (code, out)


def t_kind():
    entries = po.outline_source(SAMPLE, filename="s.py", kind="class")
    assert [(e["kind"], e["name"]) for e in entries] == [("class", "Widget")], entries
    assert po.outline_source(SAMPLE, kind="def")[0]["name"] == "top"
    assert po.outline_source(SAMPLE, kind="function")[0]["name"] == "top"
    assert all(e["kind"] == "import" for e in po.outline_source(SAMPLE, kind="import"))


def t_kind_exit_based_on_filtered():
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp) / "s.py"; p.write_text(SAMPLE, encoding="utf-8")
        assert capture([str(p), "--kind", "class"])[0] == 0
        only_fn = Path(tmp) / "f.py"; only_fn.write_text("def f():\n    pass\n", encoding="utf-8")
        # File has entries overall, but none survive the kind filter.
        assert capture([str(only_fn), "--kind", "class"])[0] == 1
        assert capture([str(only_fn)])[0] == 0


def t_none_and_exits():
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp) / "s.py"; p.write_text(SAMPLE, encoding="utf-8")
        code, out, _ = capture([str(p), "--kind", "none", "--json"])
        assert code == 1 and json.loads(out) == [], (code, out)
        empty = Path(tmp) / "e.py"; empty.write_text("# nothing\n", encoding="utf-8")
        assert capture([str(empty)])[0] == 1
        assert capture([])[0] == 2
        assert capture([str(p), "--bogus"])[0] == 2
        assert capture([str(p), "--kind", "bogus"])[0] == 2
        assert capture([str(Path(tmp) / "nope.py")])[0] == 2
        bad = Path(tmp) / "bad.py"; bad.write_text("def broken(:\n", encoding="utf-8")
        assert capture([str(bad)])[0] == 2


def t_readme_and_no_network():
    text = (BASE / "README.md").read_text(encoding="utf-8")
    assert "UNTESTED" in text
    for token in ("py_outline.py", "--json", "--kind", "--ext", "--nested", "Exit codes", "self_test.py"):
        assert token in text, token
    src = (BASE / "py_outline.py").read_text(encoding="utf-8")
    for token in ("urllib", "requests", "socket", "http.client"):
        assert token not in src.replace("no network", ""), token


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
