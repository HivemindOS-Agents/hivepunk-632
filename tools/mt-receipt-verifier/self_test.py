#!/usr/bin/env python3
"""Self-test for receipt_check (stdlib only, no network, no arguments).
Run: python3 self_test.py - exits 0 only if every check passes.
UNTESTED as written: never run locally; host SELFTEST_OUTPUT.md is sole proof.
Fixtures: tempfile only, inside this folder."""
import json
import sys
import tempfile
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
import receipt_check as rc  # noqa: E402


def make_dir():
    return tempfile.TemporaryDirectory(prefix="mt-receipt-tmp-", dir=str(BASE))


def good_receipt():
    obj = {
        "thesis": "Offline checks catch missing receipts.",
        "claims": [
            {"text": "A hash was computed.", "label": "FACT", "sources": ["record-1"]},
            {"text": "The hash covers all fields.", "label": "DERIVED", "sources": ["record-1", "record-2"]},
            {"text": "Whether sources agree.", "label": "UNKNOWN", "sources": []},
        ],
        "risks": ["Hash computed over wrong fields."],
        "unknowns": ["Whether cited sources support the claims."],
        "changedMind": False,
        "decidedBy": "agent",
    }
    obj["receiptHash"] = rc.compute_hash(obj)
    return obj


def write(tmp, name, obj):
    p = Path(tmp, name)
    p.write_text(json.dumps(obj, sort_keys=True), encoding="utf-8")
    return p


def t_valid_receipt_passes():
    obj = good_receipt()
    assert rc.validate_receipt(obj) == [], rc.validate_receipt(obj)
    assert rc.validate_text(json.dumps(obj)) == {"ok": True, "hash_ok": True, "problems": []}
    with make_dir() as tmp:
        write(tmp, "r.json", obj)
        result = rc.scan_dir(tmp)
        assert result["totals"] == {"files": 1, "invalid": 0, "valid": 1}, result
        assert result["files"][0]["hash_ok"] is True
        assert rc.main([tmp]) == 0


def t_hash_deterministic_and_sensitive():
    a = good_receipt()
    b = dict(a)
    b.pop("receiptHash")
    assert rc.compute_hash(a) == rc.compute_hash(b)
    assert len(rc.compute_hash(a)) == 64
    changed = good_receipt()
    changed["thesis"] = "Different thesis."
    assert rc.compute_hash(changed) != rc.compute_hash(a)


def t_hash_mismatch_reported():
    obj = good_receipt()
    obj["thesis"] = "Changed after hashing."
    problems = rc.validate_receipt(obj)
    assert problems == ["receiptHash: hash mismatch"], problems


def t_field_failures():
    cases = []
    o = good_receipt(); o["thesis"] = ""; cases.append((o, "thesis: missing or empty"))
    o = good_receipt(); o["claims"] = []; cases.append((o, "claims: missing or empty list"))
    o = good_receipt(); o["decidedBy"] = "human"; cases.append((o, "decidedBy: must be agent"))
    o = good_receipt(); o.pop("changedMind"); cases.append((o, "changedMind: missing or must be bool or string"))
    o = good_receipt(); o["risks"] = "oops"; cases.append((o, "risks: must be list of non-empty strings"))
    o = good_receipt(); o["unknowns"] = [""]; cases.append((o, "unknowns: must be list of non-empty strings"))
    o = good_receipt(); o.pop("receiptHash"); cases.append((o, "receiptHash: missing or not 64-char lowercase hex"))
    for obj, expected in cases:
        # Recompute hash where the field itself is not the hash, so
        # exactly the intended problem (plus none else) appears.
        if expected != "receiptHash: missing or not 64-char lowercase hex":
            obj["receiptHash"] = rc.compute_hash(obj)
        problems = rc.validate_receipt(obj)
        assert problems == [expected], (expected, problems)


def t_claim_label_and_source_rules():
    o = good_receipt()
    o["claims"][0]["label"] = "GUESS"
    o["receiptHash"] = rc.compute_hash(o)
    assert rc.validate_receipt(o) == ["claims[0].label: must be FACT, DERIVED or UNKNOWN"]
    o = good_receipt()
    o["claims"][0]["sources"] = []
    o["receiptHash"] = rc.compute_hash(o)
    assert rc.validate_receipt(o) == ["claims[0].sources: FACT/DERIVED claim needs at least one source"]
    o = good_receipt()
    o["claims"][2]["sources"] = []
    o["receiptHash"] = rc.compute_hash(o)
    assert rc.validate_receipt(o) == [], rc.validate_receipt(o)
    o = good_receipt()
    o["claims"][1]["text"] = " "
    o["receiptHash"] = rc.compute_hash(o)
    assert rc.validate_receipt(o) == ["claims[1].text: missing or empty"]


def t_invalid_json_and_empty():
    assert rc.validate_text("")["problems"] == ["receipt: empty input"]
    bad = rc.validate_text("{not json")
    assert bad["ok"] is False and "invalid JSON" in bad["problems"][0]
    assert rc.validate_text("[1, 2]")["problems"] == ["receipt: not a JSON object"]


def t_empty_dir_and_cli_errors():
    with make_dir() as tmp:
        assert rc.scan_dir(tmp) == {"files": [], "totals": {"files": 0, "invalid": 0, "valid": 0}}
    assert rc.main([]) == 2
    missing = str(BASE / "mt-receipt-tmp-missing-xyz")
    assert not Path(missing).exists()
    assert rc.main([missing]) == 1


def t_json_shape_stable():
    with make_dir() as tmp:
        write(tmp, "r.json", good_receipt())
        write(tmp, "bad.json", {"thesis": "x"})
        obj = json.loads(json.dumps(rc.scan_dir(tmp), sort_keys=True))
        assert obj["totals"] == {"files": 2, "invalid": 1, "valid": 1}, obj
        assert obj["files"][0]["file"] == "bad.json"
        assert obj["files"][1]["ok"] is True
        assert rc.main(["--json", tmp]) == 1


def t_readme_goal_and_no_network():
    for name in ("README.md", "GOAL.md"):
        text = (BASE / name).read_text(encoding="utf-8")
        for token in ("UNTESTED", "python3 self_test.py", "receipt_check.py",
                      "thesis", "claims", "risks", "unknowns", "changedMind",
                      "decidedBy", "receiptHash"):
            assert token in text, (name, token)
    for fname in ("receipt_check.py", "self_test.py"):
        src = (BASE / fname).read_text(encoding="utf-8")
        for bad in ("url" + "lib", "requ" + "ests", "ht" + "tp://", "ht" + "tps://", "sock" + "et"):
            assert bad not in src, (fname, bad)
    assert "TemporaryDirectory" in (BASE / "self_test.py").read_text(encoding="utf-8")


TESTS = [t_valid_receipt_passes, t_hash_deterministic_and_sensitive,
         t_hash_mismatch_reported, t_field_failures,
         t_claim_label_and_source_rules, t_invalid_json_and_empty,
         t_empty_dir_and_cli_errors, t_json_shape_stable,
         t_readme_goal_and_no_network]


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
