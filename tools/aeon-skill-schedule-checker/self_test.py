#!/usr/bin/env python3
"""Self-test for aeon_skill_schedule_checker (stdlib only, no network).
Run: python3 self_test.py - exits 0 only if every check passes.
UNTESTED as written: never run locally; a HivemindOS host run's
SELFTEST_OUTPUT.md is the only valid evidence. Publishes nothing."""
import json
import sys
import tempfile
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
import aeon_skill_schedule_checker as chk  # noqa: E402

GOOD_SKILL = "---\nname: demo-skill\ndescription: Short description.\n---\n\n# demo\n"
GOOD_YML = (
    "schedules:\n"
    "  - name: demo-cron\n"
    "    skill: demo-skill\n"
    '    cron: "0 9 * * *"\n'
    "  - name: demo-reactive\n"
    "    skill: demo-skill\n"
    "    reactive:\n"
    "      events: [demo.event]\n"
)
BAD_YML = (
    "schedules:\n"
    "  - name: dup\n"
    "    skill: demo-skill\n"
    '    cron: "not a cron"\n'
    "  - name: dup\n"
    "    skill: other-skill\n"
    '    cron: "0 9 * * *"\n'
)
OTHER_SKILL = "---\nname: other-skill\ndescription: Other description.\n---\n\n# other\n"


def make_snapshot(tmp, skill=GOOD_SKILL, yml=GOOD_YML, skill_dir="demo-skill"):
    root = Path(tmp) / "snap"
    (root / "skills" / skill_dir).mkdir(parents=True)
    (root / "skills" / skill_dir / "SKILL.md").write_text(skill, encoding="utf-8")
    (root / "aeon.yml").write_text(yml, encoding="utf-8")
    return root


def t_good_snapshot_zero_problems():
    with tempfile.TemporaryDirectory() as tmp:
        root = make_snapshot(tmp)
        assert chk.check_snapshot(root) == [], chk.check_snapshot(root)
        assert chk.main([str(root)]) == 0
        assert chk.main(["--json", str(root)]) == 0


def t_bad_snapshot_three_problems():
    bad_skill = "---\nname: demo-skill\ndescription: Short.\n\n# no fence\n"
    with tempfile.TemporaryDirectory() as tmp:
        root = make_snapshot(tmp, skill=bad_skill, yml=BAD_YML)
        other_dir = root / "skills" / "other-skill"
        other_dir.mkdir(parents=True)
        (other_dir / "SKILL.md").write_text(OTHER_SKILL, encoding="utf-8")
        probs = chk.check_snapshot(root)
        assert len(probs) == 3, probs
        joined = " ".join(probs)
        assert "unclosed front matter" in joined, joined
        assert "bad cron" in joined, joined
        assert "duplicate name dup" in joined, joined
        assert "unknown skill" not in joined, joined
        assert chk.main([str(root)]) == 1


def t_skill_front_matter_rules():
    cases = [
        ("name only\n", "missing front matter"),
        ("---\ndescription: x\n---\n", "missing name"),
        ("---\nname:\ndescription: x\n---\n", "empty name"),
        ("---\nname: a\n---\n", "missing description"),
        ("---\nname: a\ndescription:\n---\n", "empty description"),
        ("---\nname: a\ndescription: " + "x" * 1025 + "\n---\n", "1025"),
    ]
    for text, token in cases:
        probs, _ = chk.check_skill_text(text, "SKILL.md")
        assert any(token in p for p in probs), (token, probs)
    ok, name = chk.check_skill_text("---\nname: a\ndescription: " + "x" * 1024 + "\n---\n", "SKILL.md")
    assert ok == [] and name == "a", (ok, name)


def t_parse_good_yml():
    entries, errors = chk.parse_aeon_yml(GOOD_YML)
    assert errors == [], errors
    assert len(entries) == 2, entries
    assert entries[0]["cron"] == "0 9 * * *", entries
    assert entries[1]["events"] == ["demo.event"], entries


def t_missing_and_empty_schedules():
    assert chk.parse_aeon_yml("other: 1\n")[1] == ["aeon.yml: missing schedules"]
    entries, errors = chk.parse_aeon_yml("schedules:\n")
    assert entries == [] and errors == ["aeon.yml: empty schedules"], (entries, errors)


def t_missing_name_skill_and_trigger():
    yml = "schedules:\n  - name: x\n"
    probs = chk.check_aeon_yml(yml, {"demo-skill"})
    assert any("missing skill" in p for p in probs), probs
    assert any("missing cron and reactive" in p for p in probs), probs
    yml2 = "schedules:\n  - skill: demo-skill\n    cron: \"0 9 * * *\"\n"
    probs = chk.check_aeon_yml(yml2, {"demo-skill"})
    assert any("missing name" in p for p in probs), probs


def t_unknown_skill_rejected():
    yml = "schedules:\n  - name: x\n    skill: ghost\n    cron: \"0 9 * * *\"\n"
    probs = chk.check_aeon_yml(yml, {"demo-skill"})
    assert probs == ["aeon.yml schedule 0: unknown skill ghost"], probs


def t_cron_validation():
    for good in ("0 9 * * *", "*/5 0-23 1,15 * 1-5"):
        yml = 'schedules:\n  - name: x\n    skill: demo-skill\n    cron: "%s"\n' % good
        assert chk.check_aeon_yml(yml, {"demo-skill"}) == [], good
    for bad in ("0 9 * *", "0 9 * * * *", "a b c d e", ""):
        yml = 'schedules:\n  - name: x\n    skill: demo-skill\n    cron: "%s"\n' % bad
        probs = chk.check_aeon_yml(yml, {"demo-skill"})
        assert any("bad cron" in p or "missing cron" in p for p in probs), (bad, probs)


def t_cli_errors():
    assert chk.main([]) == 2
    assert chk.main(["/nonexistent-dir-aeon-xyz"]) == 1


def t_json_shape():
    with tempfile.TemporaryDirectory() as tmp:
        root = make_snapshot(tmp)
        probs = chk.check_snapshot(root)
        obj = {"ok": not probs, "problems": probs}
        assert json.loads(json.dumps(obj, sort_keys=True)) == {"ok": True, "problems": []}


def t_readme_and_goal_record_pinned_and_untested():
    readme = (BASE / "README.md").read_text(encoding="utf-8")
    for token in ("43516abfa6ed578c3ff40f740b7279f3a0bd7823", "UNTESTED", "python3 self_test.py", "aeon.yml", "SKILL.md", "FACT", "DERIVED", "UNKNOWN", "app/index.html"):
        assert token in readme, token
    goal = (BASE / "GOAL.md").read_text(encoding="utf-8")
    for token in ("43516abfa6ed578c3ff40f740b7279f3a0bd7823", "UNTESTED", "self_test.py", "aeon.yml", "app/index.html"):
        assert token in goal, token


def t_no_network_tokens_in_tool():
    src = (BASE / "aeon_skill_schedule_checker.py").read_text(encoding="utf-8")
    for bad in ("urllib", "requests", "http://", "https://", "socket"):
        assert bad not in src, bad
    me = (BASE / "self_test.py").read_text(encoding="utf-8")
    for bad in ("urllib", "requests", "socket"):
        assert bad not in me, bad
    assert chk.PINNED_COMMIT == "43516abfa6ed578c3ff40f740b7279f3a0bd7823"


def t_app_browser_wrapper_markers():
    app = BASE / "app" / "index.html"
    assert app.is_file(), "app/index.html missing"
    html = app.read_text(encoding="utf-8")
    for marker in ("checkSkillText", "parseAeonYml", "checkAeonYml", "checkSnapshotLike",
                   "unclosed front matter", "missing front matter", "missing name",
                   "empty name", "missing description", "empty description",
                   "missing schedules", "empty schedules", "missing skill",
                   "duplicate name", "bad cron", "missing cron and reactive events",
                   "unknown skill", "1024", "43516abfa6ed578c3ff40f740b7279f3a0bd7823",
                   "not a cron", "demo-skill", "other-skill"):
        assert marker in html, marker
    # 3-problem fixture must be embedded: dup appears as a schedule name twice
    assert html.count("dup") >= 2, html.count("dup")
    for bad in ("http://", "https://", "urllib", "requests", "socket", "fetch(", "XMLHttpRequest", "<script src"):
        assert bad not in html, bad


TESTS = [
    t_good_snapshot_zero_problems,
    t_bad_snapshot_three_problems,
    t_skill_front_matter_rules,
    t_parse_good_yml,
    t_missing_and_empty_schedules,
    t_missing_name_skill_and_trigger,
    t_unknown_skill_rejected,
    t_cron_validation,
    t_cli_errors,
    t_json_shape,
    t_readme_and_goal_record_pinned_and_untested,
    t_no_network_tokens_in_tool,
    t_app_browser_wrapper_markers,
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
