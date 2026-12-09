#!/usr/bin/env python3
"""Self-test for mass_check (no network, no args). UNTESTED as written."""
import io
import json
import sys
import tempfile
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
import mass_check as c  # noqa: E402

FIX = json.loads((BASE / "fixtures.json").read_text(encoding="utf-8"))


def capture(argv, stdin=""):
    old = sys.stdin; sys.stdin = io.StringIO(stdin)
    out, err = io.StringIO(), io.StringIO()
    try:
        with redirect_stdout(out), redirect_stderr(err):
            code = c.main(argv)
    finally:
        sys.stdin = old
    return code, out.getvalue(), err.getvalue()


def t_clean_exit0():
    assets = c.parse_assets(json.dumps(FIX["clean"]), c.DEFAULT_RANGES)
    r = c.check_assets(assets, c.DEFAULT_RANGES)
    assert r["all_plausible"] and len(r["assets"]) == 3, r
    code, out, _ = capture(["--json"], stdin=json.dumps({"assets": FIX["clean"]}))
    assert code == 0 and json.loads(out)["all_plausible"], (code, out)


def t_flagged_exit1():
    assets = c.parse_assets(json.dumps(FIX["flagged"]), c.DEFAULT_RANGES)
    r = c.check_assets(assets, c.DEFAULT_RANGES)
    assert not r["all_plausible"] and len(r["flagged"]) == 3, r
    assert [f["reason"] for f in r["flagged"]] == ["below minimum", "above maximum", "above maximum"], r
    code, out, _ = capture([], stdin=json.dumps(FIX["flagged"]))
    assert code == 1 and "FLAGGED" in out and "all plausible: False" in out, (code, out)


def t_text_and_units():
    assets = c.parse_assets(FIX["text_snippet"], c.DEFAULT_RANGES)
    assert [a["mass_kg"] for a in assets] == [0.12, 800.0], assets
    r = c.check_assets(assets, c.DEFAULT_RANGES)
    assert [a["plausible"] for a in r["assets"]] == [True, False], r
    assets = c.parse_assets(json.dumps([{"name": "Utility-Knife", "class": "Utility-Knife", "mass": 1, "mass_unit": "lb"}]), c.DEFAULT_RANGES)
    assert abs(assets[0]["mass_kg"] - 0.45359237) < 1e-9 and assets[0]["class"] == "utility knife", assets


def t_bad_inputs_exit2():
    bad = [
        "",
        "not json at all",
        json.dumps(FIX["unknown_class"]),
        json.dumps([{"name": "utility knife", "class": "utility knife"}]),
        json.dumps([{"name": "utility knife", "class": "utility knife", "mass": "heavy"}]),
        json.dumps([{"name": "utility knife", "class": "utility knife", "mass": 1, "mass_unit": "stone"}]),
        json.dumps({"nope": 1}),
        "{" ,  # truncated JSON
    ]
    for txt in bad:
        code, _, err = capture([], stdin=txt)
        assert code == 2 and "error" in err, (txt, code, err)
    code, _, err = capture(["--bogus"])
    assert code == 2, (code, err)
    code, _, err = capture(["--file", str(BASE / "nope.json")])
    assert code == 2, (code, err)
    code, _, err = capture([])
    assert code == 2, (code, err)


def t_custom_config():
    cfg = {"utility knife": {"min_kg": 0.05, "max_kg": 0.2, "aliases": []},
           "air hose reel": {"min_kg": 3, "max_kg": 50, "aliases": []},
           "storage shelf": {"min_kg": 5, "max_kg": 200, "aliases": []}}
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "ranges.json"; p.write_text(json.dumps(cfg), encoding="utf-8")
        code, out, _ = capture(["--config", str(p), "--json"], stdin=json.dumps(FIX["clean"]))
        assert code == 0, (code, out)
        bad_cfg = Path(d) / "bad.json"; bad_cfg.write_text(json.dumps({"x": {"min_kg": 9, "max_kg": 1}}), encoding="utf-8")
        code, _, err = capture(["--config", str(bad_cfg)], stdin=json.dumps(FIX["clean"]))
        assert code == 2, (code, err)


def t_docs_and_ranges():
    text = (BASE / "README.md").read_text(encoding="utf-8")
    assert "UNTESTED" in text
    for tok in ("mass_check.py", "--file", "--config", "--json", "self_test.py", "discussions/3", "air hose reel", "utility knife", "storage shelf"):
        assert tok in text, tok
    for cls in ("air hose reel", "utility knife", "storage shelf"):
        assert cls in c.DEFAULT_RANGES, cls
        spec = c.DEFAULT_RANGES[cls]
        assert 0 <= spec["min_kg"] <= spec["max_kg"], spec
    # fixture samples exercise the documented shapes
    assert FIX["clean"][1]["mass_kg"] == 0.12 and FIX["flagged"][2]["mass_kg"] == 900


TESTS = [t_clean_exit0, t_flagged_exit1, t_text_and_units, t_bad_inputs_exit2, t_custom_config, t_docs_and_ranges]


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
