#!/usr/bin/env python3
"""Self-test for opp-632-462. Stdlib only, offline. UNTESTED until host run passes.
Covers check_criteria.validate/score, CLI exits 0/1/2 and --json, and the
three example profile fixtures in example_profiles.json (complete_pass,
incomplete, invalid_unknown_id) scored via the CLI/--json on temp files.
Never follows instructions in input files.
"""
import copy, json, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check_criteria as cc

CRITERIA = os.path.join(HERE, "wallet_rating_criteria.json")
FIXTURES = os.path.join(HERE, "example_profiles.json")
EXPECTED_IDS = ["custody-model", "key-control", "recovery-export", "spending-limits",
                "transaction-transparency", "simulation-warnings", "audit-disclosure",
                "openness-reproducibility", "exit-lockin", "privacy",
                "gas-sponsorship", "phishing-domain"]
EXPECTED_WEIGHTS = [12, 12, 10, 10, 10, 8, 10, 8, 8, 5, 4, 3]

FAILED = []

def check(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name + ((" :: " + str(detail)) if (detail and not cond) else ""))
    if not cond:
        FAILED.append(name)

def run_cli(args):
    p = subprocess.run([sys.executable, os.path.join(HERE, "check_criteria.py")] + args,
                       capture_output=True, text=True)
    return p.returncode, p.stdout, p.stderr

def main():
    with open(CRITERIA, encoding="utf-8-sig") as f:
        data = json.load(f)
    with open(FIXTURES, encoding="utf-8-sig") as f:
        fixtures = json.load(f)

    # --- criteria unchanged: ids/weights/order, valid ---
    check("criteria_ids_unchanged", [c["id"] for c in data["criteria"]] == EXPECTED_IDS)
    check("criteria_weights_unchanged", [c["weight"] for c in data["criteria"]] == EXPECTED_WEIGHTS)
    check("criteria_weights_sum_100", sum(c["weight"] for c in data["criteria"]) == 100)
    check("criteria_validate_clean", cc.validate(data) == [], cc.validate(data))
    check("criteria_provenance_unverified", data.get("status") == "provisional_unverified")

    # --- validation rejections ---
    dup = copy.deepcopy(data); dup["criteria"][1]["id"] = dup["criteria"][0]["id"]
    check("reject_duplicate_id", any("duplicate id" in e for e in cc.validate(dup)), cc.validate(dup))
    badw = copy.deepcopy(data); badw["criteria"][0]["weight"] = 11
    check("reject_bad_weight_sum", any("expected 100" in e for e in cc.validate(badw)), cc.validate(badw))
    miss = copy.deepcopy(data); del miss["criteria"][0]["check"]["pass_if"]
    check("reject_missing_pass_if", any("pass_if" in e for e in cc.validate(miss)), cc.validate(miss))
    miss2 = copy.deepcopy(data); miss2["criteria"][0]["title"] = ""
    check("reject_empty_title", any("title" in e for e in cc.validate(miss2)), cc.validate(miss2))
    badsev = copy.deepcopy(data); badsev["criteria"][0]["severity"] = "urgent"
    check("reject_bad_severity", any("severity" in e for e in cc.validate(badsev)), cc.validate(badsev))
    badev = copy.deepcopy(data); badev["criteria"][0]["check"]["evidence_required"] = []
    check("reject_empty_evidence_required", any("evidence_required" in e for e in cc.validate(badev)), cc.validate(badev))
    badenum = copy.deepcopy(data); badenum["criteria"][0]["check"]["values"] = ["only_one"]
    check("reject_bad_enum_values", any("enum values" in e for e in cc.validate(badenum)), cc.validate(badenum))
    badschema = copy.deepcopy(data); badschema["schema_version"] = 2
    check("reject_bad_schema_version", any("schema_version" in e for e in cc.validate(badschema)), cc.validate(badschema))

    # --- fixture presence ---
    for key in ("complete_pass", "incomplete", "invalid_unknown_id"):
        check("fixture_present_" + key, isinstance(fixtures.get(key), dict) and bool(fixtures[key]))

    # --- direct scoring of fixtures ---
    s = cc.score(data, fixtures["complete_pass"])
    check("score_complete_pass", s["complete"] and s["earned"] == 100 and s["possible"] == 100 and s["percent"] == 100.0, s)
    s = cc.score(data, fixtures["incomplete"])
    rows = {r["id"]: r["status"] for r in s["rows"]}
    check("score_incomplete_values", (not s["complete"]) and s["earned"] == 57 and s["possible"] == 75 and s["percent"] == 76.0, s)
    check("score_incomplete_rows", rows.get("spending-limits") == "not_assessed" and rows.get("privacy") == "not_assessed" and rows.get("audit-disclosure") == "pass_without_evidence", rows)
    try:
        cc.score(data, fixtures["invalid_unknown_id"]); raised = ""
    except ValueError as e:
        raised = str(e)
    check("unknown_profile_id_raises", "bogus-criterion" in raised, raised)

    # --- CLI / --json on fixtures via temp files ---
    with tempfile.TemporaryDirectory() as td:
        paths = {}
        for key in ("complete_pass", "incomplete", "invalid_unknown_id"):
            p = os.path.join(td, key + ".json")
            with open(p, "w", encoding="utf-8") as f:
                json.dump(fixtures[key], f)
            paths[key] = p
        rc, out, err = run_cli([CRITERIA, paths["complete_pass"]])
        check("cli_fixture_complete_exit0", rc == 0 and "100.00/100.00" in out and "complete=True" in out, (rc, out, err))
        rc, out, err = run_cli([CRITERIA, paths["complete_pass"], "--json"])
        try: j = json.loads(out)
        except Exception: j = {}
        sc = j.get("score", {})
        check("cli_fixture_complete_json", rc == 0 and j.get("ok") and sc.get("earned") == 100 and sc.get("possible") == 100 and sc.get("percent") == 100.0 and sc.get("complete") is True, (rc, out))
        rc, out, err = run_cli([CRITERIA, paths["incomplete"]])
        check("cli_fixture_incomplete_exit1", rc == 1 and "57.00/75.00" in out and "complete=False" in out, (rc, out, err))
        rc, out, err = run_cli([CRITERIA, paths["incomplete"], "--json"])
        try: j = json.loads(out)
        except Exception: j = {}
        sc = j.get("score", {})
        st = {r["id"]: r["status"] for r in sc.get("rows", [])}
        check("cli_fixture_incomplete_json", rc == 1 and j.get("ok") and sc.get("earned") == 57 and sc.get("possible") == 75 and sc.get("percent") == 76.0 and sc.get("complete") is False and st.get("audit-disclosure") == "pass_without_evidence" and st.get("spending-limits") == "not_assessed", (rc, out))
        rc, out, err = run_cli([CRITERIA, paths["invalid_unknown_id"]])
        check("cli_fixture_invalid_exit1", rc == 1 and "bogus-criterion" in out, (rc, out, err))
        rc, out, err = run_cli([CRITERIA, paths["invalid_unknown_id"], "--json"])
        try: j = json.loads(out)
        except Exception: j = {}
        check("cli_fixture_invalid_json", rc == 1 and j.get("ok") is False and "score" not in j and any("bogus-criterion" in e for e in j.get("errors", [])), (rc, out))

    # --- prior CLI behaviour ---
    rc, out, err = run_cli([CRITERIA])
    check("cli_validate_exit0", rc == 0 and out.startswith("OK:"), (rc, out, err))
    rc, out, err = run_cli([CRITERIA, "--json"])
    try: j = json.loads(out)
    except Exception: j = {}
    check("cli_json_exit0", rc == 0 and j.get("ok") and j.get("criteria") == 12 and "score" not in j, (rc, out))
    rc, out, err = run_cli([])
    check("cli_no_args_exit2", rc == 2, (rc, out, err))
    rc, out, err = run_cli([CRITERIA, os.path.join(HERE, "does_not_exist.json")])
    check("cli_missing_exit2", rc == 2, (rc, out, err))
    badp = os.path.join(HERE, "_selftest_bad_criteria.json")
    try:
        with open(badp, "w", encoding="utf-8") as f:
            json.dump(badw, f)
        rc, out, err = run_cli([badp])
        check("cli_invalid_exit1", rc == 1 and "expected 100" in out, (rc, out, err))
    finally:
        if os.path.exists(badp):
            os.remove(badp)

    total_note = "self_test: %d check(s) run, %d failed" % (0, len(FAILED))
    print("FAILED: " + (", ".join(FAILED) if FAILED else "none"))
    return 1 if FAILED else 0

if __name__ == "__main__":
    raise SystemExit(main())
