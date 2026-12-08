#!/usr/bin/env python3
"""Self-test for json_check (stdlib only, no network, no args).
Run: python3 self_test.py - exits 0 only if every check passes.
UNTESTED as written: never run locally; host SELFTEST_OUTPUT.md
is sole proof. Fixtures: tempfile only, inside this folder."""
import json
import sys
import tempfile
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
import json_check as jc  # noqa: E402

CLEAN_OBJECT = '{"a": 1, "b": [true, null, {"c": "x"}]}'
CLEAN_ARRAY = '[1, 2, 3]'
DUPLICATE = '{"a": 1, "a": 2, "b": {"x": 1, "x": 2}, "c": {"y": 1, "y": 2, "y": 3}}'
PARSE_ERROR = '{"a": }'
TRAILING = '{"a": 1} extra'
EMPTY = ''


def make_dir():
    return tempfile.TemporaryDirectory(prefix="mt-json-tmp-", dir=str(BASE))


def write(tmp, rel, text):
    p = Path(tmp, rel)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")
    return p


def t_clean_passes():
    assert jc.check_text(CLEAN_OBJECT) == {"ok": True, "problems": [], "top_level_type": "object"}, jc.check_text(CLEAN_OBJECT)
    assert jc.check_text(CLEAN_ARRAY)["top_level_type"] == "array"
    assert jc.lint_text(CLEAN_OBJECT) == ([], "object")
    with make_dir() as tmp:
        write(tmp, "data.json", CLEAN_OBJECT)
        write(tmp, "sub/list.json", CLEAN_ARRAY)
        assert jc.main([tmp]) == 0
        assert jc.main(["--json", tmp]) == 0
        result = jc.scan_dir(tmp)
        assert result["totals"] == {"clean": 2, "files": 2, "files_with_problems": 0, "problems": 0}, result
        assert [f["file"] for f in result["files"]] == ["data.json", "sub/list.json"]
        assert [f["top_level_type"] for f in result["files"]] == ["object", "array"]


def t_parse_errors():
    for bad in (PARSE_ERROR, TRAILING, EMPTY):
        result = jc.check_text(bad)
        assert result["ok"] is False, (bad, result)
        assert result["top_level_type"] is None, (bad, result)
        assert len(result["problems"]) == 1, (bad, result)
        assert result["problems"][0].startswith("parse: invalid JSON"), (bad, result)


def t_duplicate_keys():
    result = jc.check_text(DUPLICATE)
    assert result["ok"] is False, result
    assert result["top_level_type"] == "object", result
    assert result["problems"] == ["duplicate-key: 'a'", "duplicate-key: 'x'", "duplicate-key: 'y'"], result
    problems, top = jc.lint_text('{"k": 1, "k": 2}')
    assert problems == ["duplicate-key: 'k'"] and top == "object", (problems, top)
    assert jc.check_text('{"a": {"b": 1}, "c": {"b": 2}}')["ok"] is True


def t_top_level_types():
    cases = [
        ('{"a": 1}', "object"),
        ('[1]', "array"),
        ('"hello"', "string"),
        ('42', "number"),
        ('3.5', "number"),
        ('-1', "number"),
        ('true', "boolean"),
        ('false', "boolean"),
        ('null', "null"),
    ]
    for text, expected in cases:
        result = jc.check_text(text)
        assert result["top_level_type"] == expected, (text, result)
        assert result["ok"] is True and result["problems"] == [], (text, result)
    assert jc.top_level_type(True) == "boolean"
    assert jc.top_level_type(1) == "number"


def t_parse_api():
    value, dups, error = jc.parse_json('{"a": [1, 2]}')
    assert value == {"a": [1, 2]} and dups == [] and error is None, (value, dups, error)
    value, dups, error = jc.parse_json(DUPLICATE)
    assert dups == ["a", "x", "y"] and error is None, (dups, error)
    value, dups, error = jc.parse_json(PARSE_ERROR)
    assert value is None and dups == [] and error is not None, (value, dups, error)


def t_cli_errors_and_exit_codes():
    with make_dir() as tmp:
        write(tmp, "bad.json", DUPLICATE)
        assert jc.main([tmp]) == 1
        assert jc.main(["--json", tmp]) == 1
    assert jc.main([]) == 2
    assert jc.main(["--bogus"]) == 2
    assert jc.main(["a", "b"]) == 2
    assert jc.main([str(BASE / "mt-json-tmp-missing-xyz")]) == 1


def t_json_shape_stable():
    with make_dir() as tmp:
        write(tmp, "bad.json", DUPLICATE)
        write(tmp, "good.json", CLEAN_OBJECT)
        result = jc.scan_dir(tmp)
        obj = json.loads(json.dumps(result, sort_keys=True))
        assert list(obj.keys()) == ["files", "totals"]
        assert list(obj["files"][0].keys()) == ["file", "ok", "problems", "top_level_type"]
        assert obj["files"][0]["file"] == "bad.json" and obj["files"][0]["ok"] is False
        assert obj["files"][1]["ok"] is True
        assert obj["totals"]["problems"] == 3 and obj["totals"]["clean"] == 1
        assert jc.scan_dir(tmp) == result


def t_readme_goal_and_no_network():
    for name in ("README.md", "GOAL.md"):
        text = (BASE / name).read_text(encoding="utf-8")
        for token in ("UNTESTED", "python3 self_test.py", "json_check.py", "Usage"):
            assert token in text, (name, token)
    banned = ["url" + "lib", "requ" + "ests", "sock" + "et", "ht" + "tp.client"]
    for fname in ("json_check.py", "self_test.py"):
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
