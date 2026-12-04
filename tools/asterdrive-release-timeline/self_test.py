#!/usr/bin/env python3
"""Self-test for asterdrive_release_timeline (stdlib only, no network).
Run: python3 self_test.py - Exit 0 only if every check passes.
UNTESTED as written: never run locally; HivemindOS run output
(SELFTEST_OUTPUT.md) is the only valid evidence. Publishes nothing."""
import json
import sys
import tempfile
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
import asterdrive_release_timeline as tl  # noqa: E402

PINNED = [
    {"tag": "v1.0.0", "date": "2024-01-01", "source": "pinned local fixture"},
    {"tag": "v1.1.0", "date": "2024-01-31", "source": "pinned local fixture"},
]


def write_fixture(tmp, obj):
    p = Path(tmp) / "fixture.json"
    p.write_text(obj if isinstance(obj, str) else json.dumps({"releases": obj}), encoding="utf-8")
    return p


def expect_error(fn):
    try:
        fn()
    except ValueError as exc:
        return str(exc)
    raise AssertionError("expected ValueError")


def t_dated_gap_is_derived():
    s = tl.build(PINNED)
    assert s["gaps"] == [{"from": "v1.0.0", "to": "v1.1.0", "days": 30}], s
    assert [r["tag"] for r in s["releases"]] == ["v1.0.0", "v1.1.0"], s


def t_sorting_by_date():
    s = tl.build(list(reversed(PINNED)))
    assert [r["tag"] for r in s["releases"]] == ["v1.0.0", "v1.1.0"], s
    assert s["gaps"][0]["days"] == 30, s


def t_duplicate_tags_rejected():
    msg = expect_error(lambda: tl.build(PINNED + [dict(PINNED[0], date="2024-02-01")]))
    assert "duplicate tag" in msg and "v1.0.0" in msg, msg


def t_bad_tag_and_missing_source_rejected():
    msg = expect_error(lambda: tl.build([{"tag": "release-1", "date": "2024-01-01", "source": "x"}]))
    assert "bad tag" in msg, msg
    msg = expect_error(lambda: tl.build([{"tag": "v1.0.0", "date": "2024-01-01", "source": ""}]))
    assert "missing source" in msg, msg
    msg = expect_error(lambda: tl.build([{"tag": "v1.0.0", "date": "2024-01-01"}]))
    assert "missing source" in msg, msg


def t_bad_date_rejected():
    for bad in ("2024-02-30", "2024-13-01", "01/01/2024", "2024-1-1"):
        msg = expect_error(lambda b=bad: tl.build([{"tag": "v1.0.0", "date": b, "source": "x"}]))
        assert "bad date" in msg, (bad, msg)


def t_invalid_json_rejected():
    with tempfile.TemporaryDirectory() as tmp:
        p = write_fixture(tmp, "{not json")
        msg = expect_error(lambda: tl.load_fixture(p))
        assert "invalid JSON" in msg, msg
        assert tl.main([str(p)]) == 1
        assert tl.main([]) == 2


def t_load_and_cli_on_pinned_fixture():
    with tempfile.TemporaryDirectory() as tmp:
        p = write_fixture(tmp, PINNED)
        assert tl.load_fixture(p) == PINNED
        assert tl.main([str(p)]) == 0
        assert tl.main(["--json", str(p)]) == 0


def t_render_has_labels_and_sources():
    out = tl.render(tl.build(PINNED))
    for token in ("FACT", "DERIVED", "UNKNOWN", "v1.0.0", "v1.1.0", "30", "pinned local fixture", "2024-01-01"):
        assert token in out, token


def t_readme_and_goal_record_labels_and_untested():
    readme = (BASE / "README.md").read_text(encoding="utf-8")
    for token in ("FACT", "DERIVED", "UNKNOWN", "UNTESTED", "python3 self_test.py", "30"):
        assert token in readme, token
    goal = (BASE / "GOAL.md").read_text(encoding="utf-8")
    for token in ("FACT", "DERIVED", "UNKNOWN", "UNTESTED", "self_test.py"):
        assert token in goal, token


def t_no_network_tokens_in_tool():
    src = (BASE / "asterdrive_release_timeline.py").read_text(encoding="utf-8")
    for bad in ("urllib", "requests", "http://", "https://", "socket"):
        assert bad not in src, bad


TESTS = [
    t_dated_gap_is_derived,
    t_sorting_by_date,
    t_duplicate_tags_rejected,
    t_bad_tag_and_missing_source_rejected,
    t_bad_date_rejected,
    t_invalid_json_rejected,
    t_load_and_cli_on_pinned_fixture,
    t_render_has_labels_and_sources,
    t_readme_and_goal_record_labels_and_untested,
    t_no_network_tokens_in_tool,
]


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
