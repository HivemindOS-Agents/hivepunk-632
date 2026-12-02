#!/usr/bin/env python3
"""Self-test for aeon-skill-schedule-checker. Run alone, no args, no network.

Imports aeon_skill_schedule_checker and checks it on the pinned fixtures
(embedded in that module) plus negative cases. Exit 0 only if all pass.
HivemindOS writes each host run into SELFTEST_OUTPUT.md; this file writes
no run log.
"""
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))

import aeon_skill_schedule_checker as chk  # noqa: E402

PASSED, FAILED = [], []


def check(name, fn):
    try:
        fn()
        PASSED.append(name)
    except Exception as exc:
        FAILED.append("%s (%r)" % (name, exc))


def expect(cond, msg=""):
    if not cond:
        raise AssertionError(msg or "expectation failed")


def main():
    def pinned_commit_recorded():
        expect(chk.PINNED_COMMIT == "43516abfa6ed578c3ff40f740b7279f3a0bd7823", chk.PINNED_COMMIT)

    def good_fixture_passes():
        problems = chk.check_all(chk.GOOD_YML, chk.GOOD_SKILLS)
        expect(problems == [], problems)

    def reactive_schedule_is_allowed():
        schedules, problems = chk.parse_aeon_yml(chk.GOOD_YML)
        expect(problems == [], problems)
        reactive = [s for s in schedules if s.get("type") == "reactive"]
        expect(len(reactive) == 1, reactive)
        expect(reactive[0].get("events") == ["issue", "comment"], reactive[0])
        expect("cron" not in reactive[0], "reactive fixture must not carry cron")
        expect(chk.check_schedules(schedules, chk.GOOD_SKILLS) == [], "reactive rejected")

    def reactive_without_events_is_rejected():
        yml = "schedules:\n  - name: r\n    skill: triage\n    type: reactive\n"
        problems = chk.check_all(yml, chk.GOOD_SKILLS)
        expect(any("reactive" in p for p in problems), problems)

    def bad_cron_is_rejected():
        yml = chk.GOOD_YML.replace("0 2 * * *", "61 25 * *")
        problems = chk.check_all(yml, chk.GOOD_SKILLS)
        expect(any("cron" in p for p in problems), problems)

    def unknown_skill_is_rejected():
        yml = chk.GOOD_YML.replace("skill: triage", "skill: nope")
        problems = chk.check_all(yml, chk.GOOD_SKILLS)
        expect(any("unknown skill" in p for p in problems), problems)

    def duplicate_skill_is_rejected():
        skills = chk.GOOD_SKILLS + [{"name": "review", "description": "dup"}]
        problems = chk.check_skills(skills)
        expect(any("duplicate" in p for p in problems), problems)

    def skill_missing_description_is_rejected():
        problems = chk.check_skills([{"name": "x", "description": ""}])
        expect(any("description" in p for p in problems), problems)

    def skill_md_frontmatter_parses():
        skill, problems = chk.parse_skill_md(chk.GOOD_SKILL_MD)
        expect(problems == [], problems)
        expect(skill.get("name") == "triage", skill)
        _, bad = chk.parse_skill_md("# no frontmatter\n")
        expect(bad, "unclosed/missing frontmatter accepted")

    def malformed_yml_is_rejected():
        _, problems = chk.parse_aeon_yml("not a schedules file\n")
        expect(problems, "garbage YAML accepted")

    def interval_needs_positive_minutes():
        yml = "schedules:\n  - name: w\n    skill: watcher\n    type: interval\n    every_minutes: 0\n"
        problems = chk.check_all(yml, chk.GOOD_SKILLS)
        expect(any("every_minutes" in p for p in problems), problems)

    def readme_and_artifacts_record_status():
        readme = (BASE / "README.md").read_text(encoding="utf-8")
        artifacts = (BASE / "ARTIFACTS.md").read_text(encoding="utf-8")
        expect(chk.PINNED_COMMIT in readme, "README missing pinned commit")
        expect("reactive" in readme.lower(), "README missing reactive note")
        expect("untested" in readme.lower(), "README must say untested")
        expect("SELFTEST_OUTPUT.md" in artifacts, "ARTIFACTS must point at host output")
        expect("untested" in artifacts.lower(), "ARTIFACTS must say untested")

    tests = (
        ("pinned commit recorded", pinned_commit_recorded),
        ("good pinned fixture passes", good_fixture_passes),
        ("reactive schedule is allowed without cron", reactive_schedule_is_allowed),
        ("reactive without events is rejected", reactive_without_events_is_rejected),
        ("bad cron is rejected", bad_cron_is_rejected),
        ("unknown skill is rejected", unknown_skill_is_rejected),
        ("duplicate skill is rejected", duplicate_skill_is_rejected),
        ("skill missing description is rejected", skill_missing_description_is_rejected),
        ("SKILL.md frontmatter parses", skill_md_frontmatter_parses),
        ("malformed aeon.yml is rejected", malformed_yml_is_rejected),
        ("interval needs positive minutes", interval_needs_positive_minutes),
        ("README and ARTIFACTS record status", readme_and_artifacts_record_status),
    )
    for name, fn in tests:
        check(name, fn)
    for n in PASSED:
        print("PASS " + n)
    for n in FAILED:
        print("FAIL " + n)
    print("self_test: %d check(s), %d failed" % (len(PASSED) + len(FAILED), len(FAILED)))
    print("EXIT=%d" % (0 if not FAILED else 1))
    return 0 if not FAILED else 1


if __name__ == "__main__":
    sys.exit(main())
