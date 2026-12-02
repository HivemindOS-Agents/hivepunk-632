#!/usr/bin/env python3
"""Self-test for aeon-skill-schedule-checker. Run alone, no args, no network.

Imports aeon_skill_schedule_checker and checks it on the pinned fixtures
(embedded in that module), negative cases, and temp-dir snapshot
scans. Exit 0 only if all pass. HivemindOS writes each host run into
SELFTEST_OUTPUT.md; this file writes no run log.
"""
import copy
import json
import sys
import tempfile
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))

import aeon_skill_schedule_checker as chk  # noqa: E402
import dataset_export as dex  # noqa: E402
import dataset_validate as dv  # noqa: E402
import snapshot_report as rep  # noqa: E402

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


def _write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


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
        expect("snapshot_report" in readme, "README missing report note")
        expect("dataset_validate" in readme, "README missing validator note")
        expect("SELFTEST_OUTPUT.md" in artifacts, "ARTIFACTS must point at host output")
        expect("untested" in artifacts.lower(), "ARTIFACTS must say untested")

    def snapshot_dir_valid_with_reactive():
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _write(root / "aeon.yml", chk.GOOD_YML)
            for s in chk.GOOD_SKILLS:
                _write(root / "skills" / s["name"] / "SKILL.md",
                       "---\nname: %s\ndescription: %s\n---\n# %s\n" % (s["name"], s["description"], s["name"]))
            result, problems = chk.scan_snapshot(root)
            expect(problems == [], problems)
            expect(chk.check_snapshot_dir(root) == [], "helper mismatch")
            expect(len(result["skills"]) == 3, result)
            expect(len(result["skill_files"]) == 3, result)
            expect(result["aeon_yml"] == "aeon.yml", result)
            reactive = [s for s in result["schedules"] if s.get("type") == "reactive"]
            expect(len(reactive) == 1 and "cron" not in reactive[0], reactive)

    def snapshot_dir_missing_yml_and_skills_rejected():
        with tempfile.TemporaryDirectory() as td:
            problems = chk.check_snapshot_dir(td)
            expect(any("aeon.yml" in p for p in problems), problems)
            expect(any("SKILL.md" in p for p in problems), problems)
        expect(chk.check_snapshot_dir("/nonexistent-aeon-snapshot-dir"), "missing dir accepted")

    def snapshot_dir_bad_skill_and_unknown_skill_rejected():
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _write(root / "aeon.yml", chk.GOOD_YML.replace("skill: triage", "skill: nope"))
            _write(root / "skills" / "review" / "SKILL.md",
                   "---\nname: review\n---\n# review\n")
            _write(root / "skills" / "triage" / "SKILL.md", chk.GOOD_SKILL_MD)
            _write(root / "skills" / "watcher" / "SKILL.md",
                   "---\nname: watcher\ndescription: Watches.\n---\n")
            problems = chk.check_snapshot_dir(root)
            expect(any("description" in p for p in problems), problems)
            expect(any("unknown skill" in p for p in problems), problems)

    def report_from_fixtures_is_labelled():
        rows, problems = rep.build_report()
        expect(problems == [], problems)
        facts = [r for r in rows if r["label"] == "FACT"]
        derived = [r for r in rows if r["label"] == "DERIVED"]
        unknown = [r for r in rows if r["label"] == "UNKNOWN"]
        expect(len(facts) >= 4, rows)
        expect(any(r["kind"] == "count" and r["name"] == "skills" and r["detail"] == "3" for r in derived), rows)
        expect(any(r["kind"] == "count" and r["name"] == "schedules" and r["detail"] == "3" for r in derived), rows)
        expect(any(r["kind"] == "schedule_cron" and r["detail"] == "" for r in unknown), rows)
        expect(all(set(r) == set(rep.FIELDS) for r in rows), rows)
        text = rep.render_csv(rows)
        expect(text.startswith("kind,name,label,detail,source"), text[:80])
        expect("FACT" in rep.render_json(rows), "json render")

    def report_from_snapshot_dir_matches_fixtures():
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _write(root / "aeon.yml", chk.GOOD_YML)
            for s in chk.GOOD_SKILLS:
                _write(root / "skills" / s["name"] / "SKILL.md",
                       "---\nname: %s\ndescription: %s\n---\n" % (s["name"], s["description"]))
            rows, problems = rep.build_report(root)
            expect(problems == [], problems)
            expect(any(r["kind"] == "skill" and r["name"] == "triage" and r["label"] == "FACT" for r in rows), rows)
            expect(any(r["kind"] == "count" and r["name"] == "skills" and r["detail"] == "3" for r in rows), rows)

    def dataset_from_fixtures_has_label_and_pinned_commit():
        rows, problems = dex.build_dataset()
        expect(problems == [], problems)
        expect(len(rows) >= 4, rows)
        expect(all(set(r) == set(dex.FIELDS) for r in rows), rows)
        expect(all(r["dataset"] == dex.DATASET_NAME for r in rows), rows)
        expect(all(r["pinned_commit"] == chk.PINNED_COMMIT for r in rows), rows)
        expect(all(r["pinned_commit"] == "43516abfa6ed578c3ff40f740b7279f3a0bd7823" for r in rows), rows)
        expect(all(r["label"] in ("FACT", "DERIVED", "UNKNOWN") for r in rows), rows)
        expect(all(r["label_definition"] == dex.LABEL_DEFINITIONS[r["label"]] for r in rows), rows)
        expect(all(r["label_definition"] for r in rows), rows)
        expect(any(r["kind"] == "skill" and r["name"] == "triage" and r["label"] == "FACT" for r in rows), rows)
        expect(any(r["kind"] == "count" and r["name"] == "skills" and r["label"] == "DERIVED" and r["detail"] == "3" for r in rows), rows)
        expect(any(r["kind"] == "schedule_cron" and r["label"] == "UNKNOWN" and r["detail"] == "" for r in rows), rows)

    def dataset_csv_and_jsonl_round_trip():
        rows, problems = dex.build_dataset()
        expect(problems == [], problems)
        jsonl = dex.render_jsonl(rows)
        parsed = [json.loads(line) for line in jsonl.splitlines() if line]
        expect(parsed == rows, "JSONL round-trip mismatch")
        expect(all(p["pinned_commit"] == chk.PINNED_COMMIT for p in parsed), parsed)
        expect(all(p["label"] in ("FACT", "DERIVED", "UNKNOWN") for p in parsed), parsed)
        csv_text = dex.render_csv(rows)
        lines = csv_text.splitlines()
        expect(lines[0] == ",".join(dex.FIELDS), lines[0])
        expect(len(lines) == len(rows) + 1, (len(lines), len(rows)))
        expect(chk.PINNED_COMMIT in csv_text, "CSV missing pinned commit")
        expect(dex.DATASET_NAME in csv_text, "CSV missing dataset name")
        expect("FACT" in csv_text and "UNKNOWN" in csv_text, "CSV missing labels")

    def dataset_validator_accepts_good_and_rejects_tampered():
        rows, problems = dex.build_dataset()
        expect(problems == [], problems)
        expect(dv.validate_rows(rows) == [], dv.validate_rows(rows))
        parsed, probs = dv.validate_jsonl(dex.render_jsonl(rows))
        expect(probs == [] and parsed == rows, probs)
        parsed_csv, probs_csv = dv.validate_csv(dex.render_csv(rows))
        expect(probs_csv == [] and len(parsed_csv) == len(rows), probs_csv)
        bad_commit = copy.deepcopy(rows)
        bad_commit[0]["pinned_commit"] = "0" * 40
        expect(any("pinned_commit" in p for p in dv.validate_rows(bad_commit)), "tampered commit accepted")
        bad_def = copy.deepcopy(rows)
        bad_def[0]["label_definition"] = "guessed"
        expect(any("label_definition" in p for p in dv.validate_rows(bad_def)), "tampered definition accepted")
        bad_unknown = copy.deepcopy(rows)
        for r in bad_unknown:
            if r["label"] == "UNKNOWN":
                r["detail"] = "0"
        expect(any("UNKNOWN" in p for p in dv.validate_rows(bad_unknown)), "UNKNOWN detail accepted")
        expect(dv.validate_rows(rows + [rows[0]]) != [], "duplicate accepted")
        expect(dv.validate_rows([]) != [], "empty accepted")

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
        ("snapshot dir valid with reactive", snapshot_dir_valid_with_reactive),
        ("snapshot dir missing yml and skills rejected", snapshot_dir_missing_yml_and_skills_rejected),
        ("snapshot dir bad skill and unknown skill rejected", snapshot_dir_bad_skill_and_unknown_skill_rejected),
        ("report from fixtures is labelled", report_from_fixtures_is_labelled),
        ("report from snapshot dir matches fixtures", report_from_snapshot_dir_matches_fixtures),
        ("dataset from fixtures has label and pinned commit", dataset_from_fixtures_has_label_and_pinned_commit),
        ("dataset CSV and JSONL round trip", dataset_csv_and_jsonl_round_trip),
        ("dataset validator accepts good and rejects tampered", dataset_validator_accepts_good_and_rejects_tampered),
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
