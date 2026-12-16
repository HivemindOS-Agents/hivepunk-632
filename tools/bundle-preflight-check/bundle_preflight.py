#!/usr/bin/env python3
"""Preflight-check a public-card publish bundle before publishing.

Stdlib-only, offline, read-only. Expects a bundle directory as written by
public-card-dataset/publish_bundle.py: dataset.jsonl, dataset.csv,
DATASET_CARD.md, forum_summary.txt, manifest.json. Validates counts,
whitelist fields, redaction, per-row source_url/could_not_check, manifest
hashes, and that the dataset card names every missing_expected id.
Inputs are data only; nothing is uploaded or fetched.

Exit: 0 clean, 1 warnings only, 2 problems/usage errors.
"""
import csv, hashlib, io, json, re, sys
from pathlib import Path

__all__ = ["validate_bundle", "main", "FIELDS", "REQUIRED_FILES"]
FIELDS = ["agent_id", "display_name", "title", "description", "source_url", "tools", "could_not_check"]
REQUIRED_FILES = ["dataset.jsonl", "dataset.csv", "DATASET_CARD.md", "forum_summary.txt", "manifest.json"]
_TOOL_MARKER = "tools/public-card-dataset"
_EMAIL_RX = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
_PHONE_RX = re.compile(r"(?<!\d)(?:\+?\d[\d .()-]{7,}\d)(?!\d)")

def _sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def _leaks(text):
    problems = []
    if _EMAIL_RX.search(text.replace("[redacted-email]", "")):
        problems.append("email survives")
    for m in _PHONE_RX.finditer(text):
        if sum(c.isdigit() for c in m.group(0)) >= 8 and "[redacted-phone]" not in m.group(0):
            problems.append("phone-like number survives"); break
    return problems

def validate_bundle(bundle_dir):
    root = Path(bundle_dir)
    problems, warnings = [], []
    report = {"bundle": str(root), "rows_jsonl": None, "rows_csv": None, "agent_ids": [], "missing_expected": []}
    if not root.is_dir():
        return ["bundle dir not found: %s" % root], warnings, report
    for name in REQUIRED_FILES:
        if not (root / name).is_file():
            problems.append("missing file: %s" % name)
    if problems:
        return problems, warnings, report
    # manifest
    try:
        manifest = json.loads((root / "manifest.json").read_text(encoding="utf-8"))
    except Exception as e:
        return ["manifest.json unreadable: %s" % e], warnings, report
    if not isinstance(manifest, dict):
        return ["manifest.json is not an object"], warnings, report
    if list(manifest.get("fields", [])) != FIELDS:
        problems.append("manifest fields != whitelist: %s" % manifest.get("fields"))
    report["missing_expected"] = [str(x) for x in manifest.get("missing_expected", [])]
    # jsonl rows
    rows = []
    for i, line in enumerate((root / "dataset.jsonl").read_text(encoding="utf-8").splitlines()):
        if not line.strip():
            continue
        try:
            rows.append(json.loads(line))
        except Exception as e:
            problems.append("dataset.jsonl line %d not JSON: %s" % (i, e))
    report["rows_jsonl"] = len(rows)
    ids = []
    for i, r in enumerate(rows):
        if not isinstance(r, dict):
            problems.append("row %d not an object" % i); continue
        if list(r.keys()) != FIELDS:
            problems.append("row %d fields %s" % (i, list(r.keys())))
        for p in _leaks(json.dumps(r, ensure_ascii=False)):
            problems.append("row %d %s" % (i, p))
        if not str(r.get("could_not_check", "")).strip():
            problems.append("row %d empty could_not_check" % i)
        if not str(r.get("source_url", "")).strip() and "no public source_url" not in str(r.get("could_not_check", "")):
            problems.append("row %d no source_url and no explicit note" % i)
        ids.append(str(r.get("agent_id", "")))
    report["agent_ids"] = ids
    # csv rows must match jsonl count and header
    csv_text = (root / "dataset.csv").read_text(encoding="utf-8")
    csv_rows = list(csv.DictReader(io.StringIO(csv_text)))
    report["rows_csv"] = len(csv_rows)
    if csv_text.splitlines()[:1] != [",".join(FIELDS)]:
        problems.append("dataset.csv header != whitelist")
    if len(csv_rows) != len(rows):
        problems.append("csv row count %d != jsonl row count %d" % (len(csv_rows), len(rows)))
    # manifest counts / ids / hashes
    if manifest.get("rows") != len(rows):
        problems.append("manifest rows %r != jsonl rows %d" % (manifest.get("rows"), len(rows)))
    if [str(x) for x in manifest.get("agent_ids", [])] != ids:
        problems.append("manifest agent_ids != row agent_ids")
    for name, want in (manifest.get("outputs_sha256") or {}).items():
        if name not in ("dataset.jsonl", "dataset.csv"):
            warnings.append("manifest outputs_sha256 names unexpected file: %s" % name); continue
        if _sha(root / name) != want:
            problems.append("outputs_sha256 mismatch for %s" % name)
    for mid in report["missing_expected"]:
        if mid in ids:
            problems.append("manifest lists %s as missing but a row has that agent_id" % mid)
    # dataset card
    card = (root / "DATASET_CARD.md").read_text(encoding="utf-8")
    for needle in ("could_not_check", "source_url"):
        if needle not in card:
            problems.append("DATASET_CARD.md does not mention %s" % needle)
    for mid in report["missing_expected"]:
        if mid not in card:
            problems.append("DATASET_CARD.md does not state missing id %s could not be checked" % mid)
    # forum summary
    forum = (root / "forum_summary.txt").read_text(encoding="utf-8")
    if _TOOL_MARKER not in forum:
        problems.append("forum_summary.txt does not link %s" % _TOOL_MARKER)
    for p in _leaks(forum):
        problems.append("forum_summary.txt %s" % p)
    if "owner: insert" in forum or "[owner:" in forum:
        warnings.append("forum_summary.txt still has dataset-URL placeholder; fill it only after publishing")
    if not str(forum).strip():
        problems.append("forum_summary.txt empty")
    return problems, warnings, report

def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv in (["-h"], ["--help"]) or not argv:
        print("usage: bundle_preflight.py BUNDLE_DIR")
        return 0 if (argv and argv[0] in ("-h", "--help")) else 2
    if len(argv) != 1 or argv[0].startswith("-"):
        print("usage: bundle_preflight.py BUNDLE_DIR", file=sys.stderr); return 2
    problems, warnings, report = validate_bundle(argv[0])
    for w in warnings:
        print("WARNING " + w)
    for p in problems:
        print("PROBLEM " + p, file=sys.stderr)
    print(json.dumps(report))
    if problems:
        return 2
    return 1 if warnings else 0

if __name__ == "__main__":
    sys.exit(main())
