#!/usr/bin/env python3
"""Self-test for opp_check (stdlib only, no network, no args).
Run: python3 self_test.py - exits 0 only if every check passes.
UNTESTED as written: never run locally; host SELFTEST_OUTPUT.md is sole proof.
Fixtures: tempfile only, inside this folder."""
import io
import json
import sys
import tempfile
from contextlib import redirect_stdout
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
import opp_check as oc  # noqa: E402

GOOD = "# Opportunity note\n\ncron: 0 9 * * 1-5\nA useful offline lead.\n"
GOOD_SNAP = "# Snapshot\n\nAll good.\n"
BAD = "no heading here\ncron: 99 25 * * 9\ncron: 0 9 * *\nrepeated line\nrepeated line\n"


def make_dir():
    return tempfile.TemporaryDirectory(prefix="opp-tmp-", dir=str(BASE))


def write(tmp, rel, text):
    p = Path(tmp, rel)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")
    return p


def capture(argv):
    buf = io.StringIO()
    with redirect_stdout(buf):
        code = oc.main(argv)
    return code, buf.getvalue()


def t_good_snapshot_clean():
    assert oc.check_text(GOOD, ".md") == {"ok": True, "problems": []}
    assert oc.check_text(GOOD_SNAP, ".md")["ok"] is True
    assert oc.check_text("plain text\n", ".txt")["ok"] is True
    with make_dir() as tmp:
        write(tmp, "note.md", GOOD)
        write(tmp, "sub/snap.md", GOOD_SNAP)
        assert oc.main([tmp]) == 0
        assert oc.main(["--json", tmp]) == 0
        result = oc.scan_dir(tmp)
        assert result["totals"] == {"clean": 2, "files": 2, "files_with_problems": 0, "problems": 0}, result
        assert [f["file"] for f in result["files"]] == ["note.md", "sub/snap.md"]


def t_cron_values():
    assert oc.cron_problem("cron: * * * * *") is None
    assert oc.cron_problem("cron: 0 9 * * 1-5") is None
    assert oc.cron_problem("cron: */15 0-23 1,15 1-12 0-7") is None
    assert oc.cron_problem("cron: 60 * * * *") is not None
    assert oc.cron_problem("cron: * 24 * * *") is not None
    assert oc.cron_problem("cron: * * 0 * *") is not None
    assert oc.cron_problem("cron: * * * 13 *") is not None
    assert oc.cron_problem("cron: * * * * 8") is not None
    assert oc.cron_problem("cron: * * * *") is not None
    assert oc.cron_problem("cron: a * * * *") is not None
    assert oc.cron_problem("cron: 5-1 * * * *") is not None
    assert oc.cron_problem("cron: */0 * * * *") is not None


def t_problems_reported():
    r = oc.check_text(BAD, ".md")
    assert r["ok"] is False, r
    assert any(p.startswith("title:") for p in r["problems"]), r
    assert any(p.startswith("cron:") for p in r["problems"]), r
    assert any(p.startswith("duplicate-line:") for p in r["problems"]), r
    assert r["problems"] == sorted(r["problems"]), r
    assert oc.check_text("", ".md")["problems"] == ["empty: file has no content"]
    assert oc.check_text("   \n", ".txt")["ok"] is False


def t_explain_opt_in():
    assert oc.explain_problem("cron: invalid minute field(s)").startswith("cron:")
    assert "never run" in oc.explain_problem("cron: x")
    assert oc.explain_problem("empty: file has no content").startswith("empty:")
    assert oc.explain_problem("title: x").startswith("title:")
    assert oc.explain_problem("duplicate-line: 'a'").startswith("duplicate-line:")
    with make_dir() as tmp:
        write(tmp, "bad.md", BAD)
        write(tmp, "good.md", GOOD)
        code, out_default = capture([tmp])
        assert code == 1 and "explain:" not in out_default, out_default
        res_default = oc.scan_dir(tmp)
        assert "explanations" not in res_default["files"][0], res_default
        code, out = capture(["--explain", tmp])
        assert code == 1, out
        lines = [l for l in out.splitlines() if l.startswith("explain: ")]
        assert len(lines) == len(res_default["files"][0]["problems"]), out
        code, outj = capture(["--json", "--explain", tmp])
        assert code == 1, outj
        obj = json.loads(outj)
        bad = [f for f in obj["files"] if f["file"] == "bad.md"][0]
        assert bad["explanations"] and len(bad["explanations"]) == len(bad["problems"]), obj
        code, outj2 = capture(["--json", tmp])
        obj2 = json.loads(outj2)
        assert all("explanations" not in f for f in obj2["files"]), obj2
        with make_dir() as tmp2:
            write(tmp2, "good.md", GOOD)
            code, out_clean = capture(["--explain", tmp2])
            assert code == 0 and "explain:" not in out_clean, out_clean


def t_only_errors():
    with make_dir() as tmp:
        write(tmp, "bad.md", BAD)
        write(tmp, "good.md", GOOD)
        write(tmp, "snap.md", GOOD_SNAP)
        code, out_default = capture([tmp])
        assert code == 1 and "good.md: ok" in out_default and "snap.md: ok" in out_default, out_default
        code, out = capture(["--only-errors", tmp])
        assert code == 1, out
        assert "good.md: ok" not in out and "snap.md: ok" not in out, out
        assert "bad.md:" in out and "opp_check: files=3" in out, out
        code, outj = capture(["--json", "--only-errors", tmp])
        assert code == 1, outj
        obj = json.loads(outj)
        assert [f["file"] for f in obj["files"]] == ["bad.md"], obj
        assert obj["totals"] == {"clean": 2, "files": 3, "files_with_problems": 1, "problems": len(obj["files"][0]["problems"])}, obj
        res = oc.scan_dir(tmp, only_errors=True)
        assert [f["file"] for f in res["files"]] == ["bad.md"] and res["totals"]["files"] == 3, res
        res_all = oc.scan_dir(tmp)
        assert len(res_all["files"]) == 3, res_all
        code, outj2 = capture(["--json", "--explain", "--only-errors", tmp])
        assert code == 1, outj2
        obj2 = json.loads(outj2)
        assert [f["file"] for f in obj2["files"]] == ["bad.md"] and obj2["files"][0]["explanations"], obj2
        code, out2 = capture(["--explain", "--only-errors", tmp])
        assert code == 1 and "explain: " in out2 and "good.md" not in out2, out2
    with make_dir() as tmp2:
        write(tmp2, "good.md", GOOD)
        code, out_clean = capture(["--only-errors", tmp2])
        assert code == 0 and "good.md: ok" not in out_clean and "files=1 clean=1" in out_clean, out_clean
        code, outj_clean = capture(["--json", "--only-errors", tmp2])
        assert code == 0, outj_clean
        obj_clean = json.loads(outj_clean)
        assert obj_clean["files"] == [] and obj_clean["totals"]["clean"] == 1, obj_clean


def t_cli_and_exits():
    with make_dir() as tmp:
        write(tmp, "bad.md", BAD)
        assert oc.main([tmp]) == 1
        assert oc.main(["--json", tmp]) == 1
        assert oc.main(["--explain", tmp]) == 1
        assert oc.main(["--only-errors", tmp]) == 1
        assert oc.main(["--json", "--explain", "--only-errors", tmp]) == 1
    assert oc.main([]) == 2
    assert oc.main(["--bogus"]) == 2
    assert oc.main(["a", "b"]) == 2
    assert oc.main([str(BASE / "opp-tmp-missing-xyz")]) == 1


def t_json_shape_stable():
    with make_dir() as tmp:
        write(tmp, "bad.md", BAD)
        write(tmp, "good.md", GOOD)
        result = oc.scan_dir(tmp)
        obj = json.loads(json.dumps(result, sort_keys=True))
        assert list(obj.keys()) == ["files", "totals"]
        assert list(obj["files"][0].keys()) == ["file", "ok", "problems"]
        assert obj["files"][0]["file"] == "bad.md" and obj["files"][0]["ok"] is False
        assert obj["totals"]["problems"] >= 1 and obj["totals"]["clean"] == 1
        assert oc.scan_dir(tmp) == result
        exp = oc.scan_dir(tmp, explain=True)
        assert list(exp["files"][0].keys()) == ["explanations", "file", "ok", "problems"] or "explanations" in exp["files"][0]


def t_readme_goal_and_no_network():
    for name in ("README.md", "GOAL.md"):
        text = (BASE / name).read_text(encoding="utf-8")
        for token in ("UNTESTED", "python3 self_test.py", "opp_check.py", "Usage", "--explain", "--only-errors"):
            assert token in text, (name, token)
    banned = ["url" + "lib", "requ" + "ests", "sock" + "et", "ht" + "tp.client"]
    for fname in ("opp_check.py", "self_test.py"):
        src = (BASE / fname).read_text(encoding="utf-8")
        for bad in banned:
            assert bad not in src, (fname, bad)
    assert "TemporaryDirectory" in (BASE / "self_test.py").read_text(encoding="utf-8")


TESTS = [t_good_snapshot_clean, t_cron_values, t_problems_reported, t_explain_opt_in, t_only_errors, t_cli_and_exits, t_json_shape_stable, t_readme_goal_and_no_network]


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
