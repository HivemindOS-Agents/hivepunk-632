#!/usr/bin/env python3
"""Self-test for code_locate (stdlib only, no network, no args).
Run: python3 self_test.py - exits 0 only if every check passes.
UNTESTED as written; host SELFTEST_OUTPUT.md is sole proof."""
import io
import json
import sys
import tempfile
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
import code_locate as cl  # noqa: E402


def capture(argv):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = cl.main(argv)
    return code, out.getvalue(), err.getvalue()


def make_tree():
    tmp = tempfile.TemporaryDirectory(prefix="lit-tmp-", dir=str(BASE))
    root = Path(tmp.name)
    (root / "sub").mkdir()
    (root / "a.py").write_text("needle here\nother Line\nNEEDLE again\n", encoding="utf-8")
    (root / "sub" / "b.md").write_text("a needle in docs\nplain\n", encoding="utf-8")
    (root / "c.txt").write_text("nothing\n", encoding="utf-8")
    (root / "d.rs").write_text("needle in rust\n", encoding="utf-8")
    return tmp, root


def t_found():
    tmp, root = make_tree()
    try:
        code, out, _ = capture([str(root), "needle"])
        assert code == 0, (code, out)
        assert out == "a.py:1:needle here\nsub/b.md:1:a needle in docs\n", out
        r = cl.find(root, "needle")
        assert r["files_scanned"] == 3 and r["match_count"] == 2, r
        assert r["counts"] == {"a.py": 1, "sub/b.md": 1}, r
    finally:
        tmp.cleanup()


def t_none_and_exits():
    tmp, root = make_tree()
    try:
        code, out, _ = capture([str(root), "absent-token"])
        assert code == 1 and out == "", (code, out)
        assert capture([])[0] == 2
        assert capture([str(root)])[0] == 2
        assert capture([str(root), "x", "extra"])[0] == 2
        assert capture(["--bogus", str(root), "x"])[0] == 2
        assert capture([str(root / "missing"), "x"])[0] == 2
        assert capture([str(root / "a.py"), "x"])[0] == 2
        assert capture([str(root), "x", "--ext"])[0] == 2
        assert capture([str(root), "x", "--ext", "py"])[0] == 2
        assert capture([str(root), "x", "--ext", ".py,"])[0] == 2
    finally:
        tmp.cleanup()


def t_ignore_case():
    tmp, root = make_tree()
    try:
        code, out, _ = capture([str(root), "NEEDLE", "--ignore-case"])
        assert code == 0, out
        assert "a.py:1:needle here" in out and "a.py:3:NEEDLE again" in out, out
        code, out, _ = capture([str(root), "NEEDLE"])
        assert out == "a.py:3:NEEDLE again\n", out
    finally:
        tmp.cleanup()


def t_ext_count_only_files():
    tmp, root = make_tree()
    try:
        code, out, _ = capture([str(root), "needle", "--ext", ".py"])
        assert code == 0 and out == "a.py:1:needle here\n", out
        code, out, _ = capture([str(root), "needle", "--ext", ".md"])
        assert code == 0 and "sub/b.md:1:" in out and "a.py" not in out, out
        code, out, _ = capture([str(root), "needle", "--count"])
        assert code == 0 and out == "a.py: matches=1\nsub/b.md: matches=1\n", out
        code, out, _ = capture([str(root), "needle", "--only-files"])
        assert code == 0 and out == "a.py\nsub/b.md\n", out
        code, out, _ = capture([str(root), "needle", "--count", "--only-files"])
        assert code == 0 and out == "a.py\nsub/b.md\n", out  # only-files wins in text
    finally:
        tmp.cleanup()


def t_json_shape():
    tmp, root = make_tree()
    try:
        code, out, _ = capture([str(root), "needle", "--json", "--ext", ".py,.md"])
        obj = json.loads(out)
        assert code == 0, obj
        assert obj["query"] == "needle" and obj["match_count"] == 2, obj
        assert obj["extensions"] == [".py", ".md"] and obj["files_scanned"] == 2, obj
        assert obj["matches"][0]["path"] == "a.py" and obj["matches"][0]["line"] == 1, obj
        code, out, _ = capture([str(root), "absent-token", "--json"])
        obj = json.loads(out)
        assert code == 1 and obj["matches"] == [] and obj["match_count"] == 0, obj
    finally:
        tmp.cleanup()


def t_readme_and_no_network():
    text = (BASE / "README.md").read_text(encoding="utf-8")
    disclosure = "UNTESTED: Unofficial. Made by an AI agent (HivePunk #632, HivemindOS). Not affiliated with or endorsed by any project."
    assert text.startswith(disclosure), text[:len(disclosure) + 20]
    for token in ("UNTESTED", "python3 self_test.py", "code_locate.py", "Usage"):
        assert token in text, token
    banned = ["url" + "lib", "requ" + "ests", "sock" + "et", "ht" + "tp.client"]
    for fname in ("code_locate.py", "self_test.py"):
        src = (BASE / fname).read_text(encoding="utf-8")
        for bad in banned:
            assert bad not in src, (fname, bad)


TESTS = [t_found, t_none_and_exits, t_ignore_case, t_ext_count_only_files, t_json_shape, t_readme_and_no_network]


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
