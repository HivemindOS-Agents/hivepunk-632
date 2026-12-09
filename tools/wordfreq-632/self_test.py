#!/usr/bin/env python3
"""Self-test for wordfreq (stdlib only, no network, no args).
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
import wordfreq as wf  # noqa: E402


def capture(argv):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = wf.main(argv)
    return code, out.getvalue(), err.getvalue()


def make_tree(base):
    (base / "a.py").write_text("def check_one(check_one):\n    return check_one + Other\n", encoding="utf-8")
    (base / "b.md").write_text("check_one and other words 123\n", encoding="utf-8")
    (base / "c.log").write_text("check_one check_one\n", encoding="utf-8")
    (base / "sub").mkdir(exist_ok=True)
    (base / "sub" / "d.py").write_text("check_two = CHECK_ONE\n", encoding="utf-8")


def t_counts_and_order():
    with tempfile.TemporaryDirectory(prefix="wf-tmp-") as tmp:
        root = Path(tmp); make_tree(root)
        r = wf.count_tokens(str(root))
        assert r["files_scanned"] == 3, r  # .log excluded by default exts
        assert r["counts"]["check_one"] == 4, r  # 3 in a.py + 1 in b.md
        assert r["frequencies"][0] == ["check_one", 4], r
        # ties sorted by word ascending: Other/check_two/etc all count 1
        words_at_1 = [w for w, c in r["frequencies"] if c == 1]
        assert words_at_1 == sorted(words_at_1), r
        code, out, _ = capture([str(root)])
        lines = out.strip().splitlines()
        assert code == 0 and lines[0] == "4\tcheck_one", out
        assert capture([str(root), "--ignore-case"])[1].splitlines()[0] == "5\tcheck_one"


def t_filters():
    with tempfile.TemporaryDirectory(prefix="wf-tmp-") as tmp:
        root = Path(tmp); make_tree(root)
        r = wf.count_tokens(str(root), exts=(".py",))
        assert r["counts"] == {"check_one": 3, "Other": 1, "CHECK_ONE": 1, "check_two": 1, "def": 1, "return": 1}, r
        r2 = wf.count_tokens(str(root), min_count=2)
        assert r2["frequencies"] == [["check_one", 4]], r2
        r3 = wf.count_tokens(str(root), top=1)
        assert r3["frequencies"] == [["check_one", 4]], r3
        code, out, _ = capture([str(root), "--ext", ".md", "--min", "2"])
        assert code == 1 and out == "", (code, out)  # no word twice in b.md alone


def t_json_and_exits():
    with tempfile.TemporaryDirectory(prefix="wf-tmp-") as tmp:
        root = Path(tmp); make_tree(root)
        code, out, _ = capture([str(root), "--json", "--top", "1"])
        obj = json.loads(out)
        assert code == 0 and obj["frequencies"] == [["check_one", 4]], obj
        assert obj["distinct"] >= 5 and obj["token_count"] >= 9, obj
        assert capture([])[0] == 2
        assert capture([str(root), "extra"])[0] == 2
        assert capture([str(root), "--bogus"])[0] == 2
        assert capture([str(root / "missing")])[0] == 2
        assert capture([str(root), "--ext", "py"])[0] == 2
        assert capture([str(root), "--min", "0"])[0] == 2
        assert capture([str(root), "--min", "abc"])[0] == 2
        assert capture([str(root), "--top", "0"])[0] == 2
        assert capture([str(root), "--top"])[0] == 2


def t_readme_and_no_network():
    text = (BASE / "README.md").read_text(encoding="utf-8")
    assert text.startswith("# wordfreq-632"), text[:80]
    for token in ("UNTESTED", "python3 self_test.py", "wordfreq.py", "Exit codes"):
        assert token in text, token
    banned = ["url" + "lib", "requ" + "ests", "sock" + "et", "ht" + "tp.client"]
    for fname in ("wordfreq.py", "self_test.py"):
        src = (BASE / fname).read_text(encoding="utf-8")
        for bad in banned:
            assert bad not in src, (fname, bad)


TESTS = [t_counts_and_order, t_filters, t_json_and_exits, t_readme_and_no_network]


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
