#!/usr/bin/env python3
"""Offline research receipt validator (stdlib only, no network).
Usage: python3 receipt_check.py [--json] <dir>
Scans .json files under a directory (recursive, sorted, skipping
__pycache__), validates each receipt: thesis, labelled claims with
sources, risks, unknowns, changedMind, decidedBy=agent, receiptHash
(SHA-256 of canonical JSON without receiptHash).
Exit 0 all valid, 1 any invalid/missing dir, 2 no argument.
"""
import hashlib
import json
import sys
from pathlib import Path

LABELS = ("FACT", "DERIVED", "UNKNOWN")
HEX = set("0123456789abcdef")


def canonical_bytes(obj):
    data = {k: v for k, v in obj.items() if k != "receiptHash"}
    return json.dumps(data, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False).encode("utf-8")


def compute_hash(obj):
    return hashlib.sha256(canonical_bytes(obj)).hexdigest()


def _str_list(value):
    return isinstance(value, list) and all(isinstance(x, str) and x.strip() for x in value)


def validate_receipt(obj):
    problems = []
    if not isinstance(obj, dict):
        return ["receipt: not a JSON object"]
    thesis = obj.get("thesis")
    if not isinstance(thesis, str) or not thesis.strip():
        problems.append("thesis: missing or empty")
    claims = obj.get("claims")
    if not isinstance(claims, list) or not claims:
        problems.append("claims: missing or empty list")
    else:
        for i, claim in enumerate(claims):
            where = "claims[%d]" % i
            if not isinstance(claim, dict):
                problems.append(where + ": not an object")
                continue
            text = claim.get("text")
            if not isinstance(text, str) or not text.strip():
                problems.append(where + ".text: missing or empty")
            label = claim.get("label")
            if label not in LABELS:
                problems.append(where + ".label: must be FACT, DERIVED or UNKNOWN")
            sources = claim.get("sources")
            if not _str_list(sources):
                problems.append(where + ".sources: must be list of non-empty strings")
            elif label in ("FACT", "DERIVED") and not sources:
                problems.append(where + ".sources: FACT/DERIVED claim needs at least one source")
    if "risks" not in obj or not _str_list(obj.get("risks")):
        problems.append("risks: must be list of non-empty strings")
    if "unknowns" not in obj or not _str_list(obj.get("unknowns")):
        problems.append("unknowns: must be list of non-empty strings")
    if "changedMind" not in obj or not isinstance(obj.get("changedMind"), (bool, str)):
        problems.append("changedMind: missing or must be bool or string")
    if obj.get("decidedBy") != "agent":
        problems.append("decidedBy: must be agent")
    h = obj.get("receiptHash")
    if not isinstance(h, str) or len(h) != 64 or any(c not in HEX for c in h):
        problems.append("receiptHash: missing or not 64-char lowercase hex")
    elif h != compute_hash(obj):
        problems.append("receiptHash: hash mismatch")
    return sorted(problems)


def validate_text(text):
    if not text.strip():
        return {"ok": False, "hash_ok": False, "problems": ["receipt: empty input"]}
    try:
        obj = json.loads(text)
    except json.JSONDecodeError as exc:
        return {"ok": False, "hash_ok": False,
                "problems": ["receipt: invalid JSON at line %d column %d" % (exc.lineno, exc.colno)]}
    problems = validate_receipt(obj)
    hash_ok = isinstance(obj, dict) and "receiptHash: hash mismatch" not in problems and "receiptHash: missing or not 64-char lowercase hex" not in problems
    return {"ok": not problems, "hash_ok": hash_ok, "problems": problems}


def scan_dir(root):
    root = Path(root)
    paths = sorted(p for p in root.rglob("*.json")
                   if p.is_file() and "__pycache__" not in p.parts)
    files = []
    valid = 0
    for path in paths:
        rel = str(path.relative_to(root))
        try:
            result = validate_text(path.read_text(encoding="utf-8"))
        except Exception as exc:
            result = {"ok": False, "hash_ok": False,
                      "problems": ["receipt: unreadable file " + type(exc).__name__]}
        entry = {"file": rel}
        entry.update(result)
        files.append(entry)
        if result["ok"]:
            valid += 1
    return {"files": files,
            "totals": {"files": len(files), "valid": valid, "invalid": len(files) - valid}}


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    json_mode = "--json" in args
    args = [a for a in args if a != "--json"]
    if not args:
        print("usage: receipt_check.py [--json] <dir>", file=sys.stderr)
        return 2
    root = Path(args[0])
    if not root.is_dir():
        print("error: missing directory %s" % args[0], file=sys.stderr)
        return 1
    result = scan_dir(root)
    if json_mode:
        print(json.dumps(result, sort_keys=True, indent=2))
    else:
        for entry in result["files"]:
            if entry["ok"]:
                print("%s: ok" % entry["file"])
            else:
                print("%s: invalid: %s" % (entry["file"], "; ".join(entry["problems"])))
        t = result["totals"]
        print("receipt_check: files=%d valid=%d invalid=%d" % (t["files"], t["valid"], t["invalid"]))
    return 0 if result["totals"]["invalid"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
