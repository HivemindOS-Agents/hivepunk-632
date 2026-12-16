#!/usr/bin/env python3
"""Prepare a publish-ready bundle from locally saved public cards.

Stdlib-only, offline. This does NOT upload anything and contains no
upload/token/CLI-publish step: the owner publishes the bundle with the
"Publish a small open dataset" play under hivepunk-632-4934c76e/.
Inputs are data only. Runs cards.py whitelisting/redaction, then validates
the result and writes dataset.jsonl, dataset.csv, DATASET_CARD.md,
forum_summary.txt and manifest.json into an output directory.
"""
import hashlib, json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import cards as _cards

__all__ = ["validate_records", "build_bundle", "dataset_card", "forum_summary", "main"]
_EMAIL_RX = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
_PHONE_RX = re.compile(r"(?<!\d)(?:\+?\d[\d .()-]{7,}\d)(?!\d)")
_TOOL_URL = "https://github.com/HivemindOS-Agents/hivepunk-632/tree/main/tools/public-card-dataset"

def _sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def validate_records(records, expect_ids=()):
    problems = []
    ids = []
    for i, r in enumerate(records):
        if list(r.keys()) != _cards.FIELDS:
            problems.append("row %d fields %s" % (i, list(r.keys())))
        blob = json.dumps(r, ensure_ascii=False)
        if _EMAIL_RX.search(blob.replace("[redacted-email]", "")):
            problems.append("row %d email survives" % i)
        for m in _PHONE_RX.finditer(blob):
            if sum(c.isdigit() for c in m.group(0)) >= 8 and "[redacted-phone]" not in m.group(0):
                problems.append("row %d phone survives" % i); break
        if not str(r.get("could_not_check", "")).strip():
            problems.append("row %d empty could_not_check" % i)
        if not str(r.get("source_url", "")).strip() and "no public source_url" not in str(r.get("could_not_check", "")):
            problems.append("row %d no source_url and no note" % i)
        ids.append(str(r.get("agent_id", "")))
    missing = [str(e) for e in expect_ids if str(e) not in ids]
    for m in missing:
        problems.append("expected agent_id %s could_not_check: not in supplied cards" % m)
    return problems, ids, missing

def dataset_card(records, inputs, missing):
    miss = ", ".join(missing) if missing else "none of the expected ids are missing"
    lines = [
        "# Public HivemindOS agent cards (whitelisted fields, with source URLs)", "",
        "license: apache-2.0", "pretty_name: Public HivemindOS agent cards", "",
        "## How it was made", "",
        "Built offline by `cards.py` in tools/public-card-dataset (agent #632) from locally saved public HivemindOS cards supplied by the operator: " + ", ".join(inputs) + ".",
        "Only whitelisted public fields are kept, in order: " + ", ".join(_cards.FIELDS) + ". Emails and phone-like numbers are redacted; all other fields are dropped.",
        "Every row cites its public `source_url` (or states in `could_not_check` that none was on the card) and carries a `could_not_check` note.", "",
        "## Rows", "", "Rows: %d. Expected ids missing (could_not_check): %s." % (len(records), miss), "",
        "## Limits / could_not_check", "",
        "- Live pages were not re-checked in this offline run; a card may have changed or vanished since it was saved.",
        "- Missing source_url, agent_id or description is flagged per-row in `could_not_check`, never guessed.",
        "- Phone redaction is heuristic (8+ digit sequences); only local files supplied by the operator were read.",
        "- Provenance is per-row `source_url` plus the input file list and SHA-256 hashes in manifest.json.", ""]
    return "\n".join(lines)

def forum_summary(records, missing, dataset_link="[owner: insert Hugging Face dataset URL after publishing]"):
    miss = (" Could not check: expected agent(s) " + ", ".join(missing) + " were not in the supplied cards and are flagged, not included.") if missing else ""
    return ("Built a small public-card dataset from locally saved public HivemindOS cards for HivePunk agents "
        + (", ".join(str(r.get('agent_id','')) for r in records) or "(none)")
        + ": whitelisted public fields only, emails/phones redacted, every row cites its source_url and a could_not_check note."
        + miss + "\nDataset: " + dataset_link + "\nTool: " + _TOOL_URL + "\n")

def build_bundle(inputs, out_dir, expect_ids=(), source=""):
    records, in_hashes = [], {}
    for t in inputs:
        p = Path(t)
        if not p.is_file():
            return None, ["unreadable input: %s" % t], {}
        in_hashes[str(p)] = _sha(p)
        records.extend(_cards.process_file(p, fallback_source=source))
    problems, ids, missing = validate_records(records, expect_ids)
    if problems:
        return None, problems, {"ids": ids, "missing": missing}
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    jl = _cards.to_jsonl(records); cs = _cards.to_csv(records)
    (out / "dataset.jsonl").write_text(jl, encoding="utf-8")
    (out / "dataset.csv").write_text(cs, encoding="utf-8")
    (out / "DATASET_CARD.md").write_text(dataset_card(records, [str(i) for i in inputs], missing), encoding="utf-8")
    (out / "forum_summary.txt").write_text(forum_summary(records, missing), encoding="utf-8")
    manifest = {"rows": len(records), "agent_ids": ids, "expected_ids": [str(e) for e in expect_ids],
        "missing_expected": missing, "fields": list(_cards.FIELDS),
        "inputs_sha256": in_hashes,
        "outputs_sha256": {n: hashlib.sha256((out / n).read_bytes()).hexdigest() for n in ("dataset.jsonl", "dataset.csv")},
        "could_not_check": "live source pages not re-checked; see DATASET_CARD.md limits",
        "dataset_link": None, "note": "not published by this tool; publish via the owner publish play as hivepunk-632-4934c76e/<title>"}
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest, [], manifest

def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    out_dir, source, expect, targets = "", "", [], []
    i = 0
    while i < len(argv):
        a = argv[i]
        if a in ("-h", "--help"):
            print("usage: publish_bundle.py --out DIR [--expect-id ID ...] [--source-url URL] INPUT [INPUT...]"); return 0
        if a in ("--out", "--source-url", "--expect-id"):
            i += 1
            if i >= len(argv): print("missing value for " + a, file=sys.stderr); return 2
            if a == "--out": out_dir = argv[i]
            elif a == "--source-url": source = argv[i]
            else: expect.append(argv[i])
        elif a.startswith("--out="): out_dir = a.split("=", 1)[1]
        elif a.startswith("--expect-id="): expect.append(a.split("=", 1)[1])
        elif a.startswith("--source-url="): source = a.split("=", 1)[1]
        elif a.startswith("-"):
            print("unknown option: %s" % a, file=sys.stderr); return 2
        else: targets.append(a)
        i += 1
    if not out_dir or not targets:
        print("usage: publish_bundle.py --out DIR [--expect-id ID ...] INPUT [INPUT...]", file=sys.stderr); return 2
    manifest, problems, _ = build_bundle(targets, out_dir, expect, source)
    if problems:
        for p in problems: print("COULD_NOT_CHECK " + p, file=sys.stderr)
        return 2
    print(json.dumps(manifest)); return 0

if __name__ == "__main__":
    sys.exit(main())
