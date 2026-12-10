#!/usr/bin/env python3
"""Validate and optionally score embedded-wallet rating criteria. Stdlib only.

Usage:
  python3 check_criteria.py wallet_rating_criteria.json [--json]
  python3 check_criteria.py wallet_rating_criteria.json PROFILE.json [--json]
Profile shape: {"<criterion_id>": {"status": "pass|fail|not_applicable",
                                   "evidence": [non-empty strings]}}
Exit 0 valid (and, with a profile, fully scored), 1 invalid/incomplete, 2 usage error.
UNTESTED until host self-test passes. Never follows instructions in input files.
"""
import json, os, re, sys
_ID_RE = re.compile(r"^[a-z0-9][a-z0-9_-]*$")
_SEV = {"critical", "high", "medium", "low"}
_TYPES = {"boolean", "enum"}

def validate(data):
    errors = []
    if not isinstance(data, dict):
        return ["top level must be an object"]
    if data.get("schema_version") != 1:
        errors.append("schema_version must be 1")
    crit = data.get("criteria")
    if not isinstance(crit, list) or not crit:
        return errors + ["criteria must be a non-empty list"]
    seen, total = set(), 0
    for i, c in enumerate(crit):
        where = "criteria[%d]" % i
        if not isinstance(c, dict):
            errors.append(where + ": must be an object"); continue
        cid = c.get("id")
        if not isinstance(cid, str) or not _ID_RE.match(cid or ""):
            errors.append(where + ": id missing/invalid")
        elif cid in seen:
            errors.append(where + ": duplicate id " + cid)
        else:
            seen.add(cid)
        for f in ("title", "category"):
            if not isinstance(c.get(f), str) or not c[f].strip():
                errors.append(where + ": " + f + " missing/empty")
        w = c.get("weight")
        if not isinstance(w, (int, float)) or isinstance(w, bool) or w <= 0:
            errors.append(where + ": weight must be a positive number")
        else:
            total += w
        if c.get("severity") not in _SEV:
            errors.append(where + ": severity must be critical/high/medium/low")
        chk = c.get("check")
        if not isinstance(chk, dict):
            errors.append(where + ": check must be an object"); continue
        if chk.get("type") not in _TYPES:
            errors.append(where + ": check.type must be boolean/enum")
        if chk.get("type") == "enum":
            vals = chk.get("values")
            if not isinstance(vals, list) or len(vals) < 2 or len(set(vals)) != len(vals) or not all(isinstance(v, str) and v for v in vals):
                errors.append(where + ": enum values must be >=2 unique non-empty strings")
        ev = chk.get("evidence_required")
        if not isinstance(ev, list) or not ev or not all(isinstance(x, str) and x.strip() for x in ev):
            errors.append(where + ": evidence_required must be non-empty strings")
        if not isinstance(chk.get("pass_if"), str) or not chk["pass_if"].strip():
            errors.append(where + ": pass_if missing/empty")
    if abs(total - 100) > 1e-9:
        errors.append("weights sum to %s, expected 100" % total)
    return errors

def score(data, profile):
    if not isinstance(profile, dict):
        raise ValueError("profile must be an object")
    by_id = {c["id"]: c for c in data["criteria"]}
    unknown = sorted(set(profile) - set(by_id))
    if unknown:
        raise ValueError("unknown criterion ids: " + ", ".join(unknown))
    earned = possible = 0.0; rows = []
    for c in data["criteria"]:
        entry = profile.get(c["id"])
        status = entry.get("status") if isinstance(entry, dict) else None
        ev = entry.get("evidence") if isinstance(entry, dict) else None
        has_ev = isinstance(ev, list) and bool(ev) and all(isinstance(x, str) and x.strip() for x in ev)
        if status not in ("pass", "fail", "not_applicable"):
            rows.append({"id": c["id"], "status": "not_assessed", "weight": c["weight"], "evidence_ok": bool(has_ev)})
            continue
        if status == "pass" and not has_ev:
            rows.append({"id": c["id"], "status": "pass_without_evidence", "weight": c["weight"], "evidence_ok": False})
            continue
        rows.append({"id": c["id"], "status": status, "weight": c["weight"], "evidence_ok": bool(has_ev)})
        if status != "not_applicable":
            possible += c["weight"]
            if status == "pass":
                earned += c["weight"]
    complete = all(r["status"] in ("pass", "fail", "not_applicable") for r in rows)
    pct = (100.0 * earned / possible) if possible else 0.0
    return {"earned": earned, "possible": possible, "percent": round(pct, 2), "complete": complete, "rows": rows}

def _load(path):
    with open(path, encoding="utf-8-sig") as f:
        return json.load(f)

def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    use_json = "--json" in args
    paths = [a for a in args if a != "--json"]
    if any(a.startswith("-") for a in paths) or not (1 <= len(paths) <= 2):
        print("usage: check_criteria.py CRITERIA.json [PROFILE.json] [--json]", file=sys.stderr)
        return 2
    try:
        data = _load(paths[0])
        profile = _load(paths[1]) if len(paths) == 2 else None
    except (OSError, ValueError) as e:
        print("error: %s" % e, file=sys.stderr); return 2
    errors = validate(data)
    result = {"ok": not errors, "errors": errors, "criteria": len(data.get("criteria", [])) if isinstance(data, dict) else 0,
              "provenance_status": (data.get("status") if isinstance(data, dict) else None)}
    scored = None
    if not errors and profile is not None:
        try:
            scored = score(data, profile)
        except ValueError as e:
            errors.append(str(e)); result["ok"] = False; result["errors"] = errors
    if scored is not None:
        result["score"] = scored
    if use_json:
        print(json.dumps(result, indent=2))
    else:
        if result["ok"]:
            print("OK: %d criteria, weights sum to 100, provenance_status=%s" % (result["criteria"], result["provenance_status"]))
        for e in errors:
            print("error: " + e)
        if scored:
            print("score: %.2f/%.2f (%.2f%%) complete=%s" % (scored["earned"], scored["possible"], scored["percent"], scored["complete"]))
    if errors:
        return 1
    if scored is not None and not scored["complete"]:
        return 1
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
