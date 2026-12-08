#!/usr/bin/env python3
"""Self-test for opp_check (stdlib only, no network, no args).
Run: python3 self_test.py - exits 0 only if every check passes.
UNTESTED as written: never run locally; host SELFTEST_OUTPUT.md
is sole proof. Fixtures: tempfile only, inside this folder."""
import json
import sys
import tempfile
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
import opp_check as oc  # noqa: E402

GOOD_AEON = 'schedules:\n- name: alpha\n  cron: "0 * * * *"\n- name: beta\n  cron: "30 2 * * *"\n'
BAD_AEON = 'schedules:\n- name: dup\n  cron: not a cron\n- name: dup\n  cron: "0 * * * *"\n'
GOOD_SKILL = '---\nname: demo-skill\ndescription: Demo skill.\n---\n# Demo\n'
BAD_SKILL = '---\nname: demo-skill\n'
EXPECTED_BAD = [
    "aeon.yml: schedule 0: bad cron 'not a cron'",
    "aeon.yml: schedule 1: duplicate name 'dup'",
    "skills/demo-skill/SKILL.md: missing description",
    "skills/demo-skill/SKILL.md: unclosed front matter",
]


def make_dir():
    return tempfile.TemporaryDirectory(prefix="opp-632-tmp-", dir=str(BASE))


def write(tmp, rel, text):
    p = Path(tmp, rel)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")
    return p


def write_snapshot(tmp, aeon, skill):
    write(tmp, "aeon.yml", aeon)
    write(tmp, "skills/demo-skill/SKILL.md", skill)


def t_bad_snapshot_four_problems():
    with make_dir() as tmp:
        write_snapshot(tmp, BAD_AEON, BAD_SKILL)
        problems = oc.check_snapshot(tmp)
        assert problems == EXPECTED_BAD, problems
        assert len(problems) == 4
        result = oc.scan_dir(tmp)
        assert result == {"ok": False, "problems": EXPECTED_BAD, "totals": {"clean": 0, "problems": 4}}, result
        assert oc.check_aeon(BAD_AEON) == EXPECTED_BAD[:2], oc.check_aeon(BAD_AEON)
        assert oc.check_skill(BAD_SKILL) == EXPECTED_BAD[2:], oc.check_skill(BAD_SKILL)
        assert oc.main([tmp]) == 1
        assert oc.main(["--json", tmp]) == 1


def t_good_snapshot_clean():
    with make_dir() as tmp:
        write_snapshot(tmp, GOOD_AEON, GOOD_SKILL)
        assert oc.check_snapshot(tmp) == []
        assert oc.scan_dir(tmp)["ok"] is True
        assert oc.main([tmp]) == 0
        assert oc.main(["--json", tmp]) == 0


def t_cron_values():
    assert oc.is_cron("0 * * * *") is True
    assert oc.is_cron("*/15 0-23 * * 1-5") is True
    assert oc.is_cron("not a cron") is False
    assert oc.is_cron("") is False
    assert oc.is_cron("0 * * *") is False
    assert oc.is_cron("0 * * * * *") is False
    assert oc.is_cron("@daily") is False


def t_json_shape_stable():
    with make_dir() as tmp:
        write_snapshot(tmp, BAD_AEON, BAD_SKILL)
        r = oc.scan_dir(tmp)
        obj = json.loads(json.dumps(r, sort_keys=True))
        assert list(obj.keys()) == ["ok", "problems", "totals"]
        assert obj["problems"] == EXPECTED_BAD
        assert oc.scan_dir(tmp) == r


def t_cli_and_exits():
    assert oc.main([]) == 2
    assert oc.main(["--bogus"]) == 2
    assert oc.main(["a", "b"]) == 2
    assert oc.main([str(BASE / "opp-632-tmp-missing-xyz")]) == 1


def t_readme_goal_and_no_network():
    for name in ("README.md", "GOAL.md"):
        text = (BASE / name).read_text(encoding="utf-8")
        for token in ("UNTESTED", "python3 self_test.py", "opp_check.py", "Usage"):
            assert token in text, (name, token)
    banned = ["url" + "lib", "requ" + "ests", "sock" + "et", "ht" + "tp.client"]
    for fname in ("opp_check.py", "self_test.py"):
        src = (BASE / fname).read_text(encoding="utf-8")
        for bad in banned:
            assert bad not in src, (fname, bad)
    assert "TemporaryDirectory" in (BASE / "self_test.py").read_text(encoding="utf-8")


TESTS = [t_bad_snapshot_four_problems, t_good_snapshot_clean, t_cron_values, t_json_shape_stable, t_cli_and_exits, t_readme_goal_and_no_network]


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
