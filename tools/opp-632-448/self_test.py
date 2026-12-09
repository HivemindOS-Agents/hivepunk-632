#!/usr/bin/env python3
"""Self-test for mass_check (no network, no args). UNTESTED as written."""
import io
import json
import re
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
    assert abs(assets[0]["mass_kg"] - 0.45359237) < 1e-6 and assets[0]["class"] == "utility knife", assets


def t_bad_inputs_exit2():
    bad = [
        "",
        "not json at all",
        json.dumps(FIX["unknown_class"]),
        json.dumps([{"name": "utility knife", "class": "utility knife"}]),
        json.dumps([{"name": "utility knife", "class": "utility knife", "mass": "heavy"}]),
        json.dumps([{"name": "utility knife", "class": "utility knife", "mass": 1, "mass_unit": "stone"}]),
        json.dumps({"nope": 1}),
        "{" ,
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
    code, _, err = capture(["--report"])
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


def t_report_generation():
    # Direct build_report against fixtures: counts, ranges, flagged table.
    clean_r = c.check_assets(c.parse_assets(json.dumps(FIX["clean"]), c.DEFAULT_RANGES), c.DEFAULT_RANGES)
    md = c.build_report(clean_r, c.DEFAULT_RANGES)
    assert "# physics:mass plausibility report" in md
    assert "- Total assets checked: 3" in md and "- Clean (plausible): 3" in md, md
    assert "- Flagged (outside plausible range): 0" in md and "- Unknown (unrecognised class): 0" in md, md
    assert "- All plausible: True" in md and "No flagged assets." in md, md
    for tok in ("| air hose reel | 3 | 50 |", "| utility knife | 0.02 | 1 |", "| storage shelf | 5 | 200 |"):
        assert tok in md, (tok, md)
    flagged_r = c.check_assets(c.parse_assets(json.dumps(FIX["flagged"]), c.DEFAULT_RANGES), c.DEFAULT_RANGES)
    md = c.build_report(flagged_r, c.DEFAULT_RANGES)
    assert "- Clean (plausible): 0" in md and "- Flagged (outside plausible range): 3" in md, md
    assert "- All plausible: False" in md, md
    assert "| name | class | mass_kg | min_kg | max_kg | reason |" in md, md
    for a in FIX["flagged"]:
        assert a["name"] in md, (a, md)
    assert "below minimum" in md and "above maximum" in md, md
    assert "| 0.4 | 3 | 50 | below minimum |" in md, md
    assert "| 5 | 0.02 | 1 | above maximum |" in md, md
    assert "| 900 | 5 | 200 | above maximum |" in md, md
    # Unknown rows (CLI itself exits 2 on unknown class) are counted/listed.
    fake = {"assets": [{"name": "mystery", "class": "mystery object", "mass_kg": 10, "min_kg": None, "max_kg": None, "plausible": None, "status": "unknown", "reason": "unknown asset class"}], "all_plausible": False}
    md = c.build_report(fake, c.DEFAULT_RANGES)
    assert "- Unknown (unrecognised class): 1" in md and "## Unknown assets" in md and "mystery object" in md, md
    with tempfile.TemporaryDirectory() as d:
        rp = Path(d) / "report.md"
        code, out, _ = capture(["--report", str(rp)], stdin=json.dumps(FIX["clean"]))
        assert code == 0 and rp.exists(), (code, out)
        text = rp.read_text(encoding="utf-8")
        assert text == c.build_report(clean_r, c.DEFAULT_RANGES), text
        assert "all plausible: True" in out, out
        # Flagged + --json: exit 1 unchanged, JSON still printed, report written (= form).
        rp2 = Path(d) / "r2.md"
        code, out, _ = capture(["--json", "--report=%s" % rp2], stdin=json.dumps(FIX["flagged"]))
        assert code == 1 and json.loads(out)["all_plausible"] is False, (code, out)
        assert rp2.read_text(encoding="utf-8") == c.build_report(flagged_r, c.DEFAULT_RANGES)
        # Custom config ranges are the ones reported.
        cfg = {"utility knife": {"min_kg": 0.05, "max_kg": 0.2, "aliases": []}, "air hose reel": {"min_kg": 3, "max_kg": 50, "aliases": []}, "storage shelf": {"min_kg": 5, "max_kg": 200, "aliases": []}}
        cp = Path(d) / "ranges.json"; cp.write_text(json.dumps(cfg), encoding="utf-8")
        rp3 = Path(d) / "r3.md"
        code, out, _ = capture(["--config", str(cp), "--report", str(rp3)], stdin=json.dumps(FIX["clean"]))
        assert code == 0, (code, out)
        assert "| utility knife | 0.05 | 0.2 |" in rp3.read_text(encoding="utf-8")
        # Bad input: exit 2 and no report file created.
        rp4 = Path(d) / "r4.md"
        code, _, err = capture(["--report", str(rp4)], stdin=json.dumps(FIX["unknown_class"]))
        assert code == 2 and not rp4.exists(), (code, err)
        # Unwritable report path: exit 2.
        code, _, err = capture(["--report", str(Path(d) / "nope" / "r.md")], stdin=json.dumps(FIX["clean"]))
        assert code == 2 and "error" in err, (code, err)


def t_docs_and_ranges():
    text = (BASE / "README.md").read_text(encoding="utf-8")
    assert "UNTESTED" in text
    for tok in ("mass_check.py", "--file", "--config", "--json", "--report", "self_test.py", "discussions/3", "air hose reel", "utility knife", "storage shelf", "app/index.html"):
        assert tok in text, tok
    for cls in ("air hose reel", "utility knife", "storage shelf"):
        assert cls in c.DEFAULT_RANGES, cls
        spec = c.DEFAULT_RANGES[cls]
        assert 0 <= spec["min_kg"] <= spec["max_kg"], spec
    assert FIX["clean"][1]["mass_kg"] == 0.12 and FIX["flagged"][2]["mass_kg"] == 900


def t_app_page():
    page = BASE / "app" / "index.html"
    assert page.exists(), page
    html = page.read_text(encoding="utf-8")
    low = html.lower()
    assert "<script src" not in low and "<link" not in low
    assert not re.search(r"\bsrc\s*=", low) and not re.search(r"\bhref\s*=", low), html[:500]
    for tok in ("http://", "https://", "fetch(", "xmlhttprequest", "websocket", "import("):
        assert tok not in low, tok
    assert "<textarea" in low and "</textarea>" in low
    assert "physics:mass" in html
    field_values = {
        "airhosereelmin": c.DEFAULT_RANGES["air hose reel"]["min_kg"],
        "airhosereelmax": c.DEFAULT_RANGES["air hose reel"]["max_kg"],
        "utilityknifemin": c.DEFAULT_RANGES["utility knife"]["min_kg"],
        "utilityknifemax": c.DEFAULT_RANGES["utility knife"]["max_kg"],
        "storageshelfmin": c.DEFAULT_RANGES["storage shelf"]["min_kg"],
        "storageshelfmax": c.DEFAULT_RANGES["storage shelf"]["max_kg"],
    }
    compact = re.sub(r"[^a-z0-9]", "", low)
    for field, val in field_values.items():
        assert field in compact, field
        m = re.search(r'id="%s"[^>]*value="%s"' % (re.escape(field), re.escape(str(val))), low)
        if m is None:
            m = re.search(r'id="%s"[^>]*value="%s"' % (re.escape(field), re.escape(("%g" % val))), low)
        assert m, (field, val)
    for tok in ("air hose reel", "utility knife", "storage shelf", "hose reel", "normalize", "resolveclass", "parseassets", "parsejsonassets", "parsestextassets", "checkassets", "extractmass", "todekg", "mass_kg", "mass_unit", "physics:mass", "0.45359237", "flagged", "clean", "unknown", "jsonstyle", "--json", "all_plausible"):
        assert tok in low, tok
    assert "min_kg:3,max_kg:50" in compact or "min_kg:3" in compact
    assert "min_kg:0.02" in compact and "max_kg:1" in compact
    assert "min_kg:5" in compact and "max_kg:200" in compact


TESTS = [t_clean_exit0, t_flagged_exit1, t_text_and_units, t_bad_inputs_exit2, t_custom_config, t_report_generation, t_docs_and_ranges, t_app_page]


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
