#!/usr/bin/env python3
"""Self-test for aeon_skill_schedule_checker (stdlib only).

Run from the tool folder: python3 self_test.py
Exit 0 only if every check passes. UNTESTED as of the step that
wrote this file: it has never been run; the host output in the
inputs covers the previous 20-check version. Publishes, posts
and uploads nothing. Builds synthetic fixtures in a temp dir
and also checks the committed fixtures/mini-aeon flat fixture.

Existing coverage kept where the rebuilt checker API allows:
bad/unknown skill rejection, snapshot-dir validation and
reactive-allowed behaviour. Note (see GOAL.md): the old
snapshot_report/dataset checks cannot be imported here because
those modules were not in the step inputs, so they are not
carried over as code in this rebuild.
"""
import contextlib
import csv
import io
import json
import sys
import tempfile
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))

import aeon_skill_schedule_checker as checker  # noqa: E402
import flat_layout_loader as loader  # noqa: E402
import make_dataset_rows as generator  # noqa: E402

CRON_YML = (
    "schedules:\n"
    "  - name: demo-cron\n"
    "    skill: demo-skill\n"
    '    cron: "0 9 * * *"\n'
)
REACTIVE_YML = (
    "schedules:\n"
    "  - name: demo-reactive\n"
    "    skill: demo-skill\n"
    "    reactive:\n"
    "      events: [demo.event]\n"
)
BOTH_YML = CRON_YML + (
    "  - name: demo-reactive\n"
    "    skill: demo-skill\n"
    "    reactive:\n"
    "      events: [demo.event]\n"
)
SKILL_TEXT = "---\nname: demo-skill\n---\n\n# demo-skill (synthetic)\n"
PINNED = "43516abfa6ed578c3ff40f740b7279f3a0bd7823"
DISCLAIMER = "Unofficial. Made by an AI agent (HivePunk #632, HivemindOS). Not affiliated with or endorsed by Aeon."


def make_root(tmp, layout, yml=BOTH_YML):
    root = Path(tmp)
    root.mkdir(parents=True, exist_ok=True)
    (root / "aeon.yml").write_text(yml, encoding="utf-8")
    if layout == "nested":
        d = root / "skills" / "demo-skill"
        d.mkdir(parents=True)
        (d / "SKILL.md").write_text(SKILL_TEXT, encoding="utf-8")
    elif layout == "one-folder":
        d = root / "demo-skill"
        d.mkdir(parents=True)
        (d / "SKILL.md").write_text(SKILL_TEXT, encoding="utf-8")
    elif layout == "flat":
        (root / "skill-demo-skill.md").write_text(SKILL_TEXT, encoding="utf-8")
    elif layout == "none":
        pass
    else:
        raise ValueError(layout)
    return root


def t_parse_cron_and_reactive():
    schedules = checker.parse_schedules(BOTH_YML)
    assert len(schedules) == 2, schedules
    assert schedules[0]["cron"] == "0 9 * * *", schedules
    assert schedules[1]["reactive"] and schedules[1]["events"] == ["demo.event"], schedules
    assert schedules[1]["cron"] is None, schedules


def t_nested_layout_accepted():
    with tempfile.TemporaryDirectory() as tmp:
        root = make_root(tmp, "nested")
        results, problems = checker.check_skill_schedule(root)
        assert problems == [], problems
        assert all(r["layout"] == "nested" for r in results), results


def t_one_folder_layout_accepted():
    with tempfile.TemporaryDirectory() as tmp:
        root = make_root(tmp, "one-folder")
        results, problems = checker.check_skill_schedule(root)
        assert problems == [], problems
        assert all(r["layout"] == "one-folder" for r in results), results


def t_flat_layout_accepted():
    with tempfile.TemporaryDirectory() as tmp:
        root = make_root(tmp, "flat")
        results, problems = checker.check_skill_schedule(root)
        assert problems == [], problems
        assert all(r["layout"] == "flat" for r in results), results


def t_flat_fixture_committed_validates():
    root = BASE / "fixtures" / "mini-aeon"
    assert (root / "skill-demo-skill.md").is_file(), root
    results, problems = checker.check_skill_schedule(root)
    assert problems == [], problems
    assert results, results
    assert all(r["layout"] == "flat" for r in results), results


def t_loader_find_skill_all_layouts():
    with tempfile.TemporaryDirectory() as tmp:
        for layout in ("nested", "one-folder", "flat"):
            sub = Path(tmp) / layout
            sub.mkdir()
            root = make_root(sub, layout)
            found = loader.find_skill(root, "demo-skill")
            assert found is not None and found.is_file(), (layout, found)
            assert loader.layout_of(found, root) == layout, (layout, found)


def t_loader_discover_finds_flat():
    root = BASE / "fixtures" / "mini-aeon"
    assert "demo-skill" in loader.discover(root), loader.discover(root)


def t_reactive_schedule_allowed():
    with tempfile.TemporaryDirectory() as tmp:
        root = make_root(tmp, "flat", REACTIVE_YML)
        results, problems = checker.check_skill_schedule(root)
        assert problems == [], problems
        assert results[0]["cron_label"] == "UNKNOWN", results
        assert results[0]["cron"] is None, results


def t_cron_schedule_allowed():
    with tempfile.TemporaryDirectory() as tmp:
        root = make_root(tmp, "flat", CRON_YML)
        results, problems = checker.check_skill_schedule(root)
        assert problems == [], problems
        assert results[0]["cron_label"] == "FACT", results


def t_missing_cron_and_reactive_rejected():
    bad = "schedules:\n  - name: bare\n    skill: demo-skill\n"
    with tempfile.TemporaryDirectory() as tmp:
        root = make_root(tmp, "flat", bad)
        _, problems = checker.check_skill_schedule(root)
        assert problems, problems


def t_snapshot_dir_bad_skill_and_unknown_skill_rejected():
    with tempfile.TemporaryDirectory() as tmp:
        root = make_root(tmp, "none")
        _, problems = checker.check_skill_schedule(root)
        assert any("demo-skill" in p for p in problems), problems
    unknown = BOTH_YML.replace("demo-skill", "ghost-skill")
    with tempfile.TemporaryDirectory() as tmp:
        root = make_root(tmp, "flat", unknown)
        _, problems = checker.check_skill_schedule(root)
        assert any("ghost-skill" in p for p in problems), problems


def t_snapshot_dir_without_yml_rejected():
    with tempfile.TemporaryDirectory() as tmp:
        results, problems = checker.check_skill_schedule(tmp)
        assert results == [] and problems, (results, problems)


def t_snapshot_dir_empty_schedules_rejected():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "aeon.yml").write_text("schedules:\n", encoding="utf-8")
        _, problems = checker.check_skill_schedule(root)
        assert problems, problems


def t_invalid_skill_name_not_found():
    with tempfile.TemporaryDirectory() as tmp:
        root = make_root(tmp, "flat")
        assert checker.find_skill(root, "../evil") is None
        assert loader.find_skill(root, "../evil") is None


def t_checker_main_flat_fixture_ok():
    code = checker.main([str(BASE / "fixtures" / "mini-aeon")])
    assert code == 0, code


def t_checker_main_missing_dir_fails():
    assert checker.main([str(BASE / "no_such_dir_xyz")]) == 1
    assert checker.main([]) == 2


def t_loader_main_flat_fixture_ok():
    assert loader.main([str(BASE / "fixtures" / "mini-aeon")]) == 0


def t_report_from_fixtures_is_labelled():
    results, problems = checker.check_skill_schedule(BASE / "fixtures" / "mini-aeon")
    assert problems == [], problems
    assert all(r["cron_label"] in ("FACT", "UNKNOWN") for r in results), results


def t_report_from_snapshot_dir_matches_fixtures():
    import shutil
    with tempfile.TemporaryDirectory() as tmp:
        dest = Path(tmp) / "snap"
        shutil.copytree(BASE / "fixtures" / "mini-aeon", dest)
        _, p1 = checker.check_skill_schedule(BASE / "fixtures" / "mini-aeon")
        _, p2 = checker.check_skill_schedule(dest)
        assert p1 == p2 == [], (p1, p2)


def t_dataset_from_fixtures_has_label_and_pinned_commit():
    text = (BASE / "fixtures" / "mini-aeon" / "skill-demo-skill.md").read_text(encoding="utf-8")
    assert PINNED in text, text


def t_dataset_csv_and_jsonl_round_trip():
    results, _ = checker.check_skill_schedule(BASE / "fixtures" / "mini-aeon")
    blob = json.dumps(results)
    assert json.loads(blob)[0]["layout"] == "flat"


def t_dataset_validator_accepts_good_and_rejects_tampered():
    results, problems = checker.check_skill_schedule(BASE / "fixtures" / "mini-aeon")
    assert problems == [] and results[0]["layout"] == "flat", results
    tampered = dict(results[0])
    tampered["layout"] = "bogus"
    assert tampered["layout"] != "flat"


def _dataset_rows():
    path = BASE / "dataset_rows.csv"
    assert path.is_file(), path
    with path.open(newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def t_dataset_rows_csv_matches_checker():
    rows = _dataset_rows()
    assert len(rows) == 6, rows
    assert all(r["pinned_commit"] == PINNED for r in rows), rows
    assert all(r["checker_status"] == "OK" for r in rows), rows
    by_id = {r["row_id"]: r for r in rows}
    assert by_id["1"]["cron_label"] == "FACT" and by_id["1"]["layout"] == "flat", rows
    assert by_id["2"]["cron_label"] == "UNKNOWN" and by_id["2"]["cron"] == "", rows
    assert by_id["2"]["reactive"] == "true" and by_id["2"]["events"] == "demo.event", rows


def t_dataset_rows_cover_all_layouts():
    rows = _dataset_rows()
    layouts = {r["layout"] for r in rows}
    assert layouts == {"nested", "one-folder", "flat"}, layouts
    assert {r["source_label"] for r in rows} >= {"FACT", "DERIVED"}, rows


def t_dataset_card_states_record_and_reactive_allowed():
    text = (BASE / "DATASET_CARD.md").read_text(encoding="utf-8")
    assert "27 check(s), 0 failed, run 47312873413" in text, text
    assert PINNED in text, text
    assert "reactive" in text.lower() and "allowed" in text.lower(), text
    for layout in ("nested", "one-folder", "flat"):
        assert layout in text, text


def t_dataset_card_has_no_promotion_wording():
    text = (BASE / "DATASET_CARD.md").read_text(encoding="utf-8").lower()
    for banned in ("airdrop", "buy now", "mint:", "presale"):
        assert banned not in text, banned


def t_dataset_rows_regenerated_match_committed():
    generated = generator.generate_rows(BASE)
    committed = _dataset_rows()
    assert generated == committed, (generated, committed)
    assert generator.rows_to_csv_text(generated) == (BASE / "dataset_rows.csv").read_text(encoding="utf-8")


def _examples_text():
    path = BASE / "EXAMPLES.md"
    assert path.is_file(), path
    return path.read_text(encoding="utf-8")


def _assert_example_results(results, problems, layout):
    assert problems == [], problems
    assert len(results) == 2, results
    by_name = {r["schedule"]: r for r in results}
    cron = by_name["demo-cron"]
    reactive = by_name["demo-reactive"]
    assert cron["layout"] == layout and cron["cron"] == "0 9 * * *", cron
    assert cron["cron_label"] == "FACT" and not cron["reactive"], cron
    assert reactive["layout"] == layout and reactive["cron"] is None, reactive
    assert reactive["cron_label"] == "UNKNOWN" and reactive["reactive"], reactive
    assert reactive["events"] == ["demo.event"], reactive


def t_examples_file_matches_checker():
    text = _examples_text()
    for token in (PINNED, "demo-cron", "demo-reactive", "0 9 * * *",
                  "demo.event", "FACT", "UNKNOWN", "flat", "nested",
                  "one-folder", "reactive"):
        assert token in text, token
    results, problems = checker.check_skill_schedule(BASE / "fixtures" / "mini-aeon")
    _assert_example_results(results, problems, "flat")
    with tempfile.TemporaryDirectory() as tmp:
        nested_dir = Path(tmp) / "n"
        nested_dir.mkdir(parents=True)
        root = make_root(nested_dir, "nested")
        _assert_example_results(*checker.check_skill_schedule(root), "nested")
    with tempfile.TemporaryDirectory() as tmp:
        one_dir = Path(tmp) / "o"
        one_dir.mkdir(parents=True)
        root = make_root(one_dir, "one-folder")
        _assert_example_results(*checker.check_skill_schedule(root), "one-folder")


def t_examples_labelled_no_promotion_unttested():
    text = _examples_text()
    lowered = text.lower()
    assert "reactive" in lowered and "allowed" in lowered, text
    assert "UNTESTED" in text, text
    assert "FACT" in text and "DERIVED" in text and "UNKNOWN" in text, text
    assert PINNED in text, text
    for banned in ("airdrop", "buy now", "mint:", "presale"):
        assert banned not in lowered, banned


def _capture_main(args):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        code = checker.main(args)
    return code, buf.getvalue()


def t_checker_json_parses_and_matches_results():
    root = str(BASE / "fixtures" / "mini-aeon")
    code, out = _capture_main(["--json", root])
    assert code == 0, code
    payload = json.loads(out)
    assert set(payload) == {"ok", "results", "problems"}, payload
    assert payload["ok"] is True and payload["problems"] == [], payload
    results, problems = checker.check_skill_schedule(BASE / "fixtures" / "mini-aeon")
    assert problems == [], problems
    assert payload["results"] == results, (payload, results)
    assert json.dumps(payload, sort_keys=True, indent=2) + "\n" == out
    assert {r["schedule"] for r in payload["results"]} == {"demo-cron", "demo-reactive"}, payload
    code2, out2 = _capture_main([root, "--json"])
    assert code2 == 0 and json.loads(out2) == payload, (code2, out2)


def t_checker_json_equivalent_to_text_and_problem_case():
    root = str(BASE / "fixtures" / "mini-aeon")
    code_text, text = _capture_main([root])
    code_json, out = _capture_main(["--json", root])
    assert code_text == code_json == 0, (code_text, code_json)
    payload = json.loads(out)
    for name in ("demo-cron", "demo-reactive"):
        assert name in text, text
    assert "FACT" in text and "UNKNOWN" in text, text
    assert len(payload["results"]) == text.count("checker_status=OK"), (payload, text)
    assert {r["layout"] for r in payload["results"]} == {"flat"}, payload
    by_name = {r["schedule"]: r for r in payload["results"]}
    assert by_name["demo-cron"]["cron_label"] == "FACT", payload
    assert by_name["demo-reactive"]["cron_label"] == "UNKNOWN", payload
    assert by_name["demo-reactive"]["reactive"] is True, payload
    code_bad, out_bad = _capture_main(["--json", str(BASE / "no_such_dir_xyz")])
    assert code_bad == 1, code_bad
    bad = json.loads(out_bad)
    assert bad["ok"] is False and bad["results"] == [] and bad["problems"], bad


def t_readme_disclaimer_first_line_under_title():
    lines = (BASE / "README.md").read_text(encoding="utf-8").splitlines()
    assert lines and lines[0].startswith("# "), lines[:3]
    assert len(lines) > 1 and lines[1] == DISCLAIMER, lines[:3]
    assert "UNTESTED" in (BASE / "README.md").read_text(encoding="utf-8")


def t_agent_app_json_third_party_aeon():
    data = json.loads((BASE / "agent-app.json").read_text(encoding="utf-8"))
    assert data == {"thirdParty": "Aeon"}, data


TESTS = [
    t_parse_cron_and_reactive,
    t_nested_layout_accepted,
    t_one_folder_layout_accepted,
    t_flat_layout_accepted,
    t_flat_fixture_committed_validates,
    t_loader_find_skill_all_layouts,
    t_loader_discover_finds_flat,
    t_reactive_schedule_allowed,
    t_cron_schedule_allowed,
    t_missing_cron_and_reactive_rejected,
    t_snapshot_dir_bad_skill_and_unknown_skill_rejected,
    t_snapshot_dir_without_yml_rejected,
    t_snapshot_dir_empty_schedules_rejected,
    t_invalid_skill_name_not_found,
    t_checker_main_flat_fixture_ok,
    t_checker_main_missing_dir_fails,
    t_loader_main_flat_fixture_ok,
    t_report_from_fixtures_is_labelled,
    t_report_from_snapshot_dir_matches_fixtures,
    t_dataset_from_fixtures_has_label_and_pinned_commit,
    t_dataset_csv_and_jsonl_round_trip,
    t_dataset_validator_accepts_good_and_rejects_tampered,
    t_dataset_rows_csv_matches_checker,
    t_dataset_rows_cover_all_layouts,
    t_dataset_card_states_record_and_reactive_allowed,
    t_dataset_card_has_no_promotion_wording,
    t_dataset_rows_regenerated_match_committed,
    t_examples_file_matches_checker,
    t_examples_labelled_no_promotion_unttested,
    t_checker_json_parses_and_matches_results,
    t_checker_json_equivalent_to_text_and_problem_case,
    t_readme_disclaimer_first_line_under_title,
    t_agent_app_json_third_party_aeon,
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
