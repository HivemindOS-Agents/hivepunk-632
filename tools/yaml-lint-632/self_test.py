#!/usr/bin/env python3
"""Self-test for yaml_lint (stdlib only, no network, no args).
Run: python3 self_test.py — exits 0 only if every check passes.
UNTESTED as written: never run locally; host SELFTEST_OUTPUT.md is sole proof."""
import io
import sys
import tempfile
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
import yaml_lint as yl  # noqa: E402


def capture(argv):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = yl.main(argv)
    return code, out.getvalue(), err.getvalue()


def t_clean_passes():
    text = "- one\n- 2\n- [3, 4]\n- {k: v}\n"
    assert yl.lint_text(text) == [], yl.lint_text(text)
    assert yl.parse_yaml(text) == ["one", 2, [3, 4], {"k": "v"}], yl.parse_yaml(text)


def t_flow_nested():
    text = "a: [1, {b: [2, 3]}, []]\nb: {x: {y: 1}, z: [true, null]}\n"
    assert yl.parse_yaml(text) == {"a": [1, {"b": [2, 3]}, []], "b": {"x": {"y": 1}, "z": [True, None]}}, yl.parse_yaml(text)
    assert yl.lint_text(text) == []
    # multi-line flow and flow inside a block sequence item
    text2 = "items:\n  - [1,\n     2]\n  - {k: v}\n"
    assert yl.parse_yaml(text2) == {"items": [[1, 2], {"k": "v"}]}, yl.parse_yaml(text2)
    assert yl.parse_yaml("- [x, 'a]b', \"c,d\"]\n") == [["x", "a]b", "c,d"]]


def t_block_nesting():
    text = "name: test\nlist:\n- a\n- b\nobj:\n  x: 1\n  y: two\nseq:\n  - k: v\n    k2: 2\n  - k: v2\n"
    assert yl.parse_yaml(text) == {"name": "test", "list": ["a", "b"], "obj": {"x": 1, "y": "two"}, "seq": [{"k": "v", "k2": 2}, {"k": "v2"}]}, yl.parse_yaml(text)
    assert yl.parse_yaml("") is None
    assert yl.parse_yaml("# only a comment\n") is None
    assert yl.lint_text("---\n- 1\n...\n") == []


def t_rejections():
    bad = [
        "- [1, 2\n",          # unterminated flow sequence
        "a: {k: v\n",          # unterminated flow mapping
        "- [1, 2}\n",          # mismatched closer
        "a: 1\na: 2\n",        # duplicate key
        "\ta: 1\n",            # tab indentation
        'a: "unterminated\n',   # unterminated quote
        "a: [1,, 2]\n",        # empty flow value
    ]
    for text in bad:
        errors = yl.lint_text(text)
        assert errors and "parse: invalid YAML" in errors[0], (text, errors)
    assert "unterminated flow" in yl.lint_text("- [1, 2\n")[0]


def t_cli():
    with tempfile.TemporaryDirectory(prefix="yaml-lint-") as tmp:
        root = Path(tmp)
        good = root / "good.yaml"
        good.write_text("- one\n- 2\n- [3, 4]\n- {k: v}\n", encoding="utf-8")
        code, out, _ = capture([str(good)])
        assert code == 0 and out.startswith("OK "), (code, out)
        badf = root / "bad.yaml"
        badf.write_text("- [1, 2\n", encoding="utf-8")
        code, out, _ = capture([str(badf)])
        assert code == 1 and "parse: invalid YAML" in out and "unterminated flow" in out, (code, out)
        assert capture([])[0] == 2
        assert capture([str(good), str(badf)])[0] == 2
        assert capture(["--bogus"])[0] == 2
        assert capture([str(root / "nope.yaml")])[0] == 2


def t_readme():
    text = (BASE / "README.md").read_text(encoding="utf-8")
    assert text.startswith("# yaml-lint-632"), text[:80]
    for token in ("UNTESTED", "python3 self_test.py", "yaml_lint.py", "Exit codes", "unterminated flow"):
        assert token in text, token


TESTS = [t_clean_passes, t_flow_nested, t_block_nesting, t_rejections, t_cli, t_readme]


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
