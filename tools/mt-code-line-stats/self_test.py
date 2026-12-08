#!/usr/bin/env python3
"""Self-test for md_links (stdlib only, no network, no arguments).
Run: python3 self_test.py - exits 0 only if every check passes.
UNTESTED as written: never run locally; host SELFTEST_OUTPUT.md is sole proof.
Fixtures: tempfile only, inside this folder."""
import json
import sys
import tempfile
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
import md_links as ml  # noqa: E402


def make_dir():
    return tempfile.TemporaryDirectory(prefix="mt-code-tmp-", dir=str(BASE))


def t_link_extraction():
    text = "[guide](guide.md) and [other](sub/page.md)\nno link here\n[again](guide.md#part)\n"
    links = ml.extract_links(text)
    assert links == [{"line": 1, "target": "guide.md"},
                     {"line": 1, "target": "sub/page.md"},
                     {"line": 3, "target": "guide.md#part"}], links
    assert ml.extract_links("plain text") == []


def t_existing_local_link_ok():
    with make_dir() as tmp:
        Path(tmp, "guide.md").write_text("guide", encoding="utf-8")
        Path(tmp, "a.md").write_text("[guide](guide.md)", encoding="utf-8")
        result = ml.scan_dir(tmp)
        assert result["links"] == [{"file": "a.md", "line": 1, "ok": True, "target": "guide.md"}], result
        assert result["totals"] == {"broken": 0, "files": 2, "links": 1}
        assert ml.main([tmp]) == 0


def t_broken_local_link_reported():
    with make_dir() as tmp:
        Path(tmp, "a.md").write_text("[missing](nope.md)", encoding="utf-8")
        result = ml.scan_dir(tmp)
        assert result["links"][0]["ok"] is False
        assert result["totals"]["broken"] == 1
        assert ml.main([tmp]) == 1


def t_external_fragment_and_mailto_ignored():
    with make_dir() as tmp:
        Path(tmp, "a.md").write_text(
            "[ext](foo://example.invalid/x) [frag](#section) [mail](mailto:a@example.invalid)",
            encoding="utf-8")
        result = ml.scan_dir(tmp)
        assert len(result["links"]) == 3
        assert all(e["ok"] for e in result["links"])
        assert ml.main([tmp]) == 0


def t_nested_relative_link_resolved():
    with make_dir() as tmp:
        sub = Path(tmp, "sub")
        sub.mkdir()
        Path(sub, "page.md").write_text("page", encoding="utf-8")
        Path(tmp, "a.md").write_text("[p](sub/page.md) [bad](sub/missing.md)", encoding="utf-8")
        result = ml.scan_dir(tmp)
        by_target = {e["target"]: e["ok"] for e in result["links"]}
        assert by_target == {"sub/page.md": True, "sub/missing.md": False}, by_target


def t_empty_dir_and_cli_errors():
    with make_dir() as tmp:
        assert ml.scan_dir(tmp) == {"links": [], "totals": {"broken": 0, "files": 0, "links": 0}}
    assert ml.main([]) == 2
    missing = str(BASE / "mt-code-tmp-missing-xyz")
    assert not Path(missing).exists()
    assert ml.main([missing]) == 1


def t_json_shape_stable():
    with make_dir() as tmp:
        Path(tmp, "a.md").write_text("[x](b.md)", encoding="utf-8")
        Path(tmp, "b.md").write_text("b", encoding="utf-8")
        obj = json.loads(json.dumps(ml.scan_dir(tmp), sort_keys=True))
        assert obj["links"] == [{"file": "a.md", "line": 1, "ok": True, "target": "b.md"}]
        assert obj["totals"] == {"broken": 0, "files": 2, "links": 1}
        assert ml.main(["--json", tmp]) == 0


def t_readme_goal_and_no_network():
    for name in ("README.md", "GOAL.md"):
        text = (BASE / name).read_text(encoding="utf-8")
        for token in ("UNTESTED", "python3 self_test.py", "md_links.py"):
            assert token in text, (name, token)
    for fname in ("md_links.py", "self_test.py"):
        src = (BASE / fname).read_text(encoding="utf-8")
        for bad in ("url" + "lib", "requ" + "ests", "ht" + "tp://", "ht" + "tps://", "sock" + "et"):
            assert bad not in src, (fname, bad)
    assert "TemporaryDirectory" in (BASE / "self_test.py").read_text(encoding="utf-8")


TESTS = [t_link_extraction, t_existing_local_link_ok,
         t_broken_local_link_reported, t_external_fragment_and_mailto_ignored,
         t_nested_relative_link_resolved, t_empty_dir_and_cli_errors,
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
