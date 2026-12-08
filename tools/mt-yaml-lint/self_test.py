#!/usr/bin/env python3
"""Self-test for yaml_check (stdlib only, no network, no args).
Run: python3 self_test.py - exits 0 only if every check passes.
UNTESTED as written: never run locally; host SELFTEST_OUTPUT.md
is sole proof. Fixtures: tempfile only, inside this folder."""
import json
import sys
import tempfile
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
import yaml_check as yc  # noqa: E402

CLEAN_MAP = "name: example\nvalues:\n  - 1\n  - 2\nnested:\n  a: true\n  b: null\n"
CLEAN_SEQ = "- one\n- 2\n- [3, 4]\n- {k: v}\n"
CLEAN_FLOW = "{a: 1, b: [true, null, {c: x}]}\n"
CLEAN_SEQ_MAP = "- name: first\n  v: 1\n- name: second\n  v: 2\n"
DUPLICATE = "a: 1\na: 2\nb:\n  x: 1\n  x: 2\nc: {y: 1, y: 2}\n"
BAD_FLOW = "a: [1, 2\n"
BAD_QUOTE = 'a: "unterminated\n'
BAD_INDENT = "a:\n  b: 1\n c: 2\n"
BAD_NOCOLON = "just some words\nother line\n"
BAD_TAB = "a:\n\tb: 1\n"
BAD_ANCHOR = "a: &ref 1\n"


def make_dir():
    return tempfile.TemporaryDirectory(prefix="mt-yaml-tmp-", dir=str(BASE))


def write(tmp, rel, text):
    p = Path(tmp, rel)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")
    return p


def t_clean_passes():
    for text, top in [(CLEAN_MAP, "object"), (CLEAN_SEQ, "array"),
                      (CLEAN_FLOW, "object"), (CLEAN_SEQ_MAP, "array")]:
        result = yc.check_text(text)
        assert result == {"ok": True, "problems": [], "top_level_type": top}, (text, result)
    value, dups = yc.parse_yaml(CLEAN_MAP)
    assert value == {"name": "example", "values": [1, 2], "nested": {"a": True, "b": None}}, value
    assert dups == []
    value, dups = yc.parse_yaml(CLEAN_SEQ_MAP)
    assert value == [{"name": "first", "v": 1}, {"name": "second", "v": 2}], value
    with make_dir() as tmp:
        write(tmp, "data.yaml", CLEAN_MAP)
        write(tmp, "sub/list.yml", CLEAN_SEQ)
        assert yc.main([tmp]) == 0
        assert yc.main(["--json", tmp]) == 0
        result = yc.scan_dir(tmp)
        assert result["totals"] == {"clean": 2, "files": 2, "files_with_problems": 0, "problems": 0}, result
        assert [f["file"] for f in result["files"]] == ["data.yaml", "sub/list.yml"]
        assert [f["top_level_type"] for f in result["files"]] == ["object", "array"]


def t_parse_errors():
    for bad in (BAD_FLOW, BAD_QUOTE, BAD_INDENT, BAD_NOCOLON, BAD_TAB, BAD_ANCHOR):
        result = yc.check_text(bad)
        assert result["ok"] is False, (bad, result)
        assert result["top_level_type"] is None, (bad, result)
        assert len(result["problems"]) == 1, (bad, result)
        assert result["problems"][0].startswith("parse: invalid YAML"), (bad, result)


def t_duplicate_keys():
    result = yc.check_text(DUPLICATE)
    assert result["ok"] is False, result
    assert result["top_level_type"] == "object", result
    assert result["problems"] == ["duplicate-key: 'a'", "duplicate-key: 'x'", "duplicate-key: 'y'"], result
    assert yc.check_text("- a: 1\n  a: 2\n")["problems"] == ["duplicate-key: 'a'"]
    assert yc.check_text("a:\n  b: 1\nc:\n  b: 2\n")["ok"] is True
    value, dups = yc.parse_yaml(DUPLICATE)
    assert dups == ["a", "x", "y"], dups


def t_top_level_types():
    cases = [("a: 1\n", "object"), ("- 1\n- 2\n", "array"),
             ("hello\n", "string"), ("'quoted'\n", "string"),
             ('"dq"\n', "string"), ("42\n", "number"), ("3.5\n", "number"),
             ("true\n", "boolean"), ("false\n", "boolean"),
             ("null\n", "null"), ("~\n", "null"), ("\n# comment\n", "null"),
             ("---\na: 1\n...\n", "object"), ("a: 1 # trailing\n", "object")]
    for text, expected in cases:
        result = yc.check_text(text)
        assert result["top_level_type"] == expected, (text, result)
        assert result["ok"] is True and result["problems"] == [], (text, result)
    assert yc.top_level_type(True) == "boolean"
    assert yc.top_level_type(1) == "number"
    assert yc.lint_text(CLEAN_FLOW) == ([], "object")


def t_parse_api():
    value, dups = yc.parse_yaml("a: [1, 2]\n")
    assert value == {"a": [1, 2]} and dups == [], (value, dups)
    value, dups = yc.parse_yaml("{a: 'x y', b: \"z\"}\n")
    assert value == {"a": "x y", "b": "z"}, value
    value, dups = yc.parse_yaml("a: 1\nb: 2\n")
    assert value == {"a": 1, "b": 2}
    try:
        yc.parse_yaml(BAD_FLOW)
    except yc.YamlError:
        pass
    else:
        raise AssertionError("expected YamlError")


def t_cli_errors_and_exit_codes():
    with make_dir() as tmp:
        write(tmp, "bad.yaml", DUPLICATE)
        assert yc.main([tmp]) == 1
        assert yc.main(["--json", tmp]) == 1
    assert yc.main([]) == 2
    assert yc.main(["--bogus"]) == 2
    assert yc.main(["a", "b"]) == 2
    assert yc.main([str(BASE / "mt-yaml-tmp-missing-xyz")]) == 1


def t_json_shape_stable():
    with make_dir() as tmp:
        write(tmp, "bad.yml", DUPLICATE)
        write(tmp, "good.yaml", CLEAN_MAP)
        result = yc.scan_dir(tmp)
        obj = json.loads(json.dumps(result, sort_keys=True))
        assert list(obj.keys()) == ["files", "totals"]
        assert list(obj["files"][0].keys()) == ["file", "ok", "problems", "top_level_type"]
        assert obj["files"][0]["file"] == "bad.yml" and obj["files"][0]["ok"] is False
        assert obj["files"][1]["ok"] is True
        assert obj["totals"]["problems"] == 3 and obj["totals"]["clean"] == 1
        assert yc.scan_dir(tmp) == result


def t_readme_goal_and_no_network():
    for name in ("README.md", "GOAL.md"):
        text = (BASE / name).read_text(encoding="utf-8")
        for token in ("UNTESTED", "python3 self_test.py", "yaml_check.py", "Usage"):
            assert token in text, (name, token)
    # Ban network/third-party imports with word boundary after yaml so
    # legitimate 'import yaml_check' (yaml + underscore) is allowed,
    # while a real 'import yaml' / 'from yaml ...' is still forbidden.
    # Built by concatenation so this source does not contain the banned text.
    banned = ["url" + "lib", "requ" + "ests", "sock" + "et", "ht" + "tp.client",
              "import yam" + "l ", "import yam" + "l\n", "import yam" + "l\t",
              "from yam" + "l ", "from yam" + "l\n", "from yam" + "l\t"]
    for fname in ("yaml_check.py", "self_test.py"):
        src = (BASE / fname).read_text(encoding="utf-8")
        for bad in banned:
            assert bad not in src, (fname, bad)
    assert "TemporaryDirectory" in (BASE / "self_test.py").read_text(encoding="utf-8")


TESTS = [t_clean_passes, t_parse_errors, t_duplicate_keys,
         t_top_level_types, t_parse_api, t_cli_errors_and_exit_codes,
         t_json_shape_stable, t_readme_goal_and_no_network]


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
