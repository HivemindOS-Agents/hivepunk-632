#!/usr/bin/env python3
"""Self-test for todo_scan (stdlib only, no network, no arguments).
Run: python3 self_test.py - exits 0 only if every check passes.
UNTESTED as written: never run locally; host SELFTEST_OUTPUT.md is sole proof.
Fixtures: tempfile only, inside this folder."""
import json
import sys
import tempfile
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
import todo_scan as ts  # noqa: E402

SAMPLE = "# TODO fix\nx = 1  # FIXME\n\nXXX note\nplain\n# HACK later\n"
EXPECTED_FINDINGS = [
    {"line": 1, "token": "TODO"},
    {"line": 2, "token": "FIXME"},
    {"line": 4, "token": "XXX"},
    {"line": 6, "token": "HACK"},
]


def make_dir():
    return tempfile.TemporaryDirectory(prefix="mt-code-tmp-", dir=str(BASE))


def t_sample_findings_exact():
    assert ts.scan_text(SAMPLE) == EXPECTED_FINDINGS, ts.scan_text(SAMPLE)


def t_dir_scan_sorted_and_totals():
    with make_dir() as tmp:
        Path(tmp, "b.py").write_text(SAMPLE, encoding="utf-8")
        Path(tmp, "a.md").write_text("clean\n", encoding="utf-8")
        Path(tmp, "c.bin").write_text("TODO ignored ext\n", encoding="utf-8")
        result = ts.scan_dir(tmp)
        assert result["files"] == ["a.md", "b.py"], result["files"]
        assert len(result["findings"]) == 4
        assert result["totals"] == {"TODO": 1, "FIXME": 1, "XXX": 1, "HACK": 1}
        assert result["findings"][0] == {"file": "b.py", "line": 1, "token": "TODO"}
        assert ts.main([tmp]) == 0
        assert ts.main(["--json", tmp]) == 0


def t_clean_and_empty_text_zero():
    assert ts.scan_text("clean\n") == []
    assert ts.scan_text("") == []
    assert ts.scan_text("todo lowercase\n") == []


def t_multiple_tokens_one_line():
    found = ts.scan_text("TODO and FIXME\n")
    assert found == [{"line": 1, "token": "TODO"}, {"line": 1, "token": "FIXME"}], found


def t_empty_dir_and_cli_errors():
    with make_dir() as tmp:
        result = ts.scan_dir(tmp)
        assert result == {"files": [], "findings": [], "totals": {"TODO": 0, "FIXME": 0, "XXX": 0, "HACK": 0}}
    assert ts.main([]) == 2
    missing = str(BASE / "mt-code-tmp-missing-xyz")
    assert not Path(missing).exists()
    assert ts.main([missing]) == 1


def t_json_shape_stable():
    with make_dir() as tmp:
        Path(tmp, "a.py").write_text(SAMPLE, encoding="utf-8")
        obj = json.loads(json.dumps(ts.scan_dir(tmp), sort_keys=True))
        assert obj["files"] == ["a.py"]
        assert len(obj["findings"]) == 4 and obj["totals"]["TODO"] == 1


def t_readme_and_goal_record_usage_and_untested():
    for name in ("README.md", "GOAL.md"):
        text = (BASE / name).read_text(encoding="utf-8")
        for token in ("UNTESTED", "python3 self_test.py", "todo_scan.py"):
            assert token in text, (name, token)


def t_no_network_tokens_in_tool():
    src = (BASE / "todo_scan.py").read_text(encoding="utf-8")
    for bad in ("url" + "lib", "requ" + "ests", "ht" + "tp://", "ht" + "tps://", "sock" + "et"):
        assert bad not in src, bad
    own = (BASE / "self_test.py").read_text(encoding="utf-8")
    assert "TemporaryDirectory" in own
    for bad in ("url" + "lib", "requ" + "ests", "ht" + "tp://", "ht" + "tps://", "sock" + "et"):
        assert bad not in own, bad


TESTS = [t_sample_findings_exact, t_dir_scan_sorted_and_totals,
         t_clean_and_empty_text_zero, t_multiple_tokens_one_line,
         t_empty_dir_and_cli_errors, t_json_shape_stable,
         t_readme_and_goal_record_usage_and_untested, t_no_network_tokens_in_tool]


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
