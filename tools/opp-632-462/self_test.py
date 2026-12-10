#!/usr/bin/env python3
"""Offline self-test for check_criteria.py + wallet_rating_criteria.json."""
import copy, json, os, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check_criteria as cc
CHECKS = []
def check(name, cond, extra=""):
    CHECKS.append(bool(cond))
    print(("PASS " if cond else "FAIL ") + name + ((" " + str(extra)) if (extra and not cond) else ""))
def main():
    data = json.load(open(os.path.join(HERE, "wallet_rating_criteria.json"), encoding="utf-8"))
    check("shipped_criteria_valid", cc.validate(data) == [], cc.validate(data))
    check("twelve_criteria", len(data["criteria"]) == 12, len(data["criteria"]))
    check("weights_sum_100", sum(c["weight"] for c in data["criteria"]) == 100)
    check("unique_ids", len({c["id"] for c in data["criteria"]}) == 12)
    check("provenance_marked_unverified", data["status"] == "provisional_unverified" and "1871" in data["provenance"]["proposed_source_url"])
    cats = {c["category"] for c in data["criteria"]}
    check("categories", {"custody", "security", "portability", "transparency", "privacy"} <= cats, cats)
    bad = copy.deepcopy(data); bad["criteria"][1]["id"] = bad["criteria"][0]["id"]
    check("rejects_duplicate_id", any("duplicate" in e for e in cc.validate(bad)), cc.validate(bad))
    bad = copy.deepcopy(data); bad["criteria"][0]["weight"] += 1
    check("rejects_bad_weight_sum", any("sum" in e for e in cc.validate(bad)), cc.validate(bad))
    bad = copy.deepcopy(data); del bad["criteria"][0]["check"]["pass_if"]
    check("rejects_missing_pass_if", any("pass_if" in e for e in cc.validate(bad)), cc.validate(bad))
    bad = copy.deepcopy(data); bad["criteria"][0]["check"] = {"type": "enum", "values": ["only"], "evidence_required": ["x"], "pass_if": "y"}
    check("rejects_single_enum_value", any("enum" in e for e in cc.validate(bad)), cc.validate(bad))
    profile = {}
    for c in data["criteria"]:
        profile[c["id"]] = {"status": "pass", "evidence": ["sample evidence"]}
    profile[data["criteria"][0]["id"]] = {"status": "fail", "evidence": []}
    s = cc.score(data, profile)
    check("score_fail_first", s["complete"] and s["earned"] == 88 and s["possible"] == 100 and s["percent"] == 88.0, s)
    partial = dict(profile); del partial[data["criteria"][0]["id"]]
    s2 = cc.score(data, partial)
    check("partial_is_incomplete", not s2["complete"] and s2["rows"][0]["status"] == "not_assessed", s2)
    noev = copy.deepcopy(profile); noev[data["criteria"][2]["id"]] = {"status": "pass", "evidence": []}
    s3 = cc.score(data, noev)
    check("pass_without_evidence_not_counted", any(r["status"] == "pass_without_evidence" for r in s3["rows"]) and not s3["complete"], s3)
    try:
        cc.score(data, {"nope": {"status": "pass", "evidence": ["x"]}}); raised = False
    except ValueError:
        raised = True
    check("unknown_profile_id_raises", raised)
    script = os.path.join(HERE, "check_criteria.py")
    crit = os.path.join(HERE, "wallet_rating_criteria.json")
    def run(*a):
        return subprocess.run([sys.executable, script, *a], capture_output=True, text=True)
    p = run(crit); check("cli_validate_exit0", p.returncode == 0 and "OK" in p.stdout, (p.returncode, p.stdout, p.stderr))
    p = run("--json", crit)
    try:
        d = json.loads(p.stdout); okj = p.returncode == 0 and d["ok"] and d["criteria"] == 12
    except Exception:
        okj = False
    check("cli_json_exit0", okj, (p.returncode, p.stdout))
    with tempfile.TemporaryDirectory() as td:
        prof_path = os.path.join(td, "profile.json")
        json.dump(profile, open(prof_path, "w"))
        p = run(crit, prof_path); check("cli_score_exit0", p.returncode == 0 and "88.00%" in p.stdout, (p.returncode, p.stdout))
        bad_path = os.path.join(td, "bad.json"); json.dump(bad, open(bad_path, "w"))
        p = run(bad_path); check("cli_invalid_exit1", p.returncode == 1, p.returncode)
    p = run(); check("cli_no_args_exit2", p.returncode == 2, p.returncode)
    p = run(os.path.join(HERE, "missing.json")); check("cli_missing_exit2", p.returncode == 2, p.returncode)
    print("self_test: %d check(s), %d failed" % (len(CHECKS), sum(1 for ok in CHECKS if not ok)))
    return 1 if not all(CHECKS) else 0
if __name__ == "__main__":
    raise SystemExit(main())
