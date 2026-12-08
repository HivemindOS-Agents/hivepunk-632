#!/usr/bin/env python3
"""Self-test for json_check (stdlib only, no network, no arguments).
Run: python3 self_test.py - exits 0 only if every check passes.
UNTESTED as written: never run locally; host SELFTEST_OUTPUT.md is sole proof.
Fixtures: tempfile only, inside this folder."""
import json
import sys
import tempfile
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
import json_check as jc  # noqa: E402


def make_dir():
    return tempfile.TemporaryDirectory(prefix="mt-code-tmp-", dir=str(BASE))


def t_valid_object_array_scalar():
    assert jc.validate_text('{"a": 1}') == {"ok": True, "error": ""}
    assert jc.validate_text('[1, 2, 3]') == {"ok": True, "error": ""}
    assert jc.validate_text('42') == {"ok": True, "error": ""}
    assert jc.validate_text('"text"') == {"ok": True, "error": ""}


def t_invalid_syntax_reports_line_column():
    result = jc.validate_text('{"a": }')
    assert result["ok"] is False
    assert "line 1" in result["error"] and "column" in result["error"], result
    assert jc.validate_text('{bad}') ["ok"] is False
    assert jc.validate_text('{"a": 1,}') ["ok"] is False


def t_empty_input_is_error():
    assert jc.validate_text("") == {"ok": False, "error": "empty input"}
    assert jc.validate_text("  \n  ") == {"ok": False, "error": "empty input"}


def t_dir_scan_sorted_and_totals():
    with make_dir() as tmp:
        Path(tmp, "b.json").write_text('{"a": }', encoding="utf-8")
        Path(tmp, "a.json").write_text('{"x": 1}', encoding="utf-8")
        Path(tmp, "c.txt").write_text('{"ignored": true}', encoding="utf-8")
        result = jc.scan_dir(tmp)
        assert result["files"][0]["file"] == "a.json" and result["files"][0]["ok"] is True
        assert result["files"][1]["ok"] is False
        assert result["totals"] == {"files": 2, "valid": 1, "invalid": 1}
        assert jc.main([tmp]) == 1


def t_all_valid_dir_cli_zero():
    with make_dir() as tmp:
        Path(tmp, "a.json").write_text('[]', encoding="utf-8")
        assert jc.main([tmp]) == 0
        assert jc.main(["--json", tmp]) == 0


def t_empty_dir_and_cli_errors():
    with make_dir() as tmp:
        result = jc.scan_dir(tmp)
        assert result == {"files": [], "totals": {"files": 0, "valid": 0, "invalid": 0}}
    assert jc.main([]) == 2
    missing = str(BASE / "mt-code-tmp-missing-xyz")
    assert not Path(missing).exists()
    assert jc.main([missing]) == 1


def t_json_shape_stable():
    with make_dir() as tmp:
        Path(tmp, "a.json").write_text('{"k": [1]}', encoding="utf-8")
        obj = json.loads(json.dumps(jc.scan_dir(tmp), sort_keys=True))
        assert obj["files"] == [{"error": "", "file": "a.json", "ok": True}]
        assert obj["totals"] == {"files": 1, "invalid": 0, "valid": 1}


def t_readme_goal_and_no_network():
    for name in ("README.md", "GOAL.md"):
        text = (BASE / name).read_text(encoding="utf-8")
        for token in ("UNTESTED", "python3 self_test.py", "json_check.py"):
            assert token in text, (name, token)
    for fname in ("json_check.py", "self_test.py"):
        src = (BASE / fname).read_text(encoding="utf-8")
        for bad in ("url" + "lib", "requ" + "ests", "ht" + "tp://", "ht" + "tps://", "sock" + "et"):
            assert bad not in src, (fname, bad)
    assert "TemporaryDirectory" in (BASE / "self_test.py").read_text(encoding="utf-8")


TESTS = [t_valid_object_array_scalar, t_invalid_syntax_reports_line_column,
         t_empty_input_is_error, t_dir_scan_sorted_and_totals,
         t_all_valid_dir_cli_zero, t_empty_dir_and_cli_errors,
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
