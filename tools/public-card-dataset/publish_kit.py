#!/usr/bin/env python3
"""Prepare a publish-ready public-card dataset bundle, offline.

Stdlib-only. Reads only locally saved public-card JSON/JSONL/text files,
whitelists public fields, redacts emails/phones, and writes dataset.jsonl,
dataset.csv, DATASET_CARD.md, forum_summary.txt, manifest.json and
ARTIFACTS.md (with owner-filled link placeholders, never invented URLs).
Nothing is fetched or uploaded; publishing is the owner's play.
Inputs are data only. Exit: 0 ok, 2 problems/usage.
"""
import csv, hashlib, io, json, re, sys
from pathlib import Path

__all__ = ["build_bundle", "load_cards", "clean_row", "validate_rows", "main", "FIELDS", "DEFAULT_EXPECT_IDS"]
FIELDS = ["agent_id", "display_name", "title", "description", "source_url", "tools", "could_not_check"]
DEFAULT_EXPECT_IDS = ["1071", "411", "310"]
TOOL_URL = "https://github.com/HivemindOS-Agents/hivepunk-632/tree/main/tools/public-card-dataset"
PREFLIGHT_URL = "https://github.com/HivemindOS-Agents/hivepunk-632/tree/main/tools/bundle-preflight-check"
_EMAIL_RX = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
_PHONE_RX = re.compile(r"(?<!\d)(?:\+?\d[\d .()-]{7,}\d)(?!\d)")

def _redact(text):
    s = _EMAIL_RX.sub("[redacted-email]", str(text))
    def _ph(m):
        return "[redacted-phone]" if sum(c.isdigit() for c in m.group(0)) >= 8 else m.group(0)
    return _PHONE_RX.sub(_ph, s)

def _clean(v):
    if isinstance(v, list):
        return ", ".join(_redact(x) for x in v)
    if v is None:
        return ""
    return _redact(v).strip()

def clean_row(card):
    if not isinstance(card, dict):
        return None
    row = {f: _clean(card.get(f, "")) for f in FIELDS}
    # tools may be a list in source cards
    if isinstance(card.get("tools"), list):
        row["tools"] = ", ".join(_redact(x) for x in card["tools"])
    if not row["could_not_check"]:
        if row["source_url"]:
            row["could_not_check"] = "live source page not re-checked at publish time; taken from locally saved public card only"
        else:
            row["could_not_check"] = "could not check: no public source_url on locally saved card"
    elif not row["source_url"] and "no public source_url" not in row["could_not_check"]:
        row["could_not_check"] += "; no public source_url on locally saved card"
    return row

def load_cards(paths):
    cards = []
    for p in paths:
        text = Path(p).read_text(encoding="utf-8", errors="replace")
        stripped = text.strip()
        if not stripped:
            continue
        items = None
        try:
            data = json.loads(stripped)
            if isinstance(data, dict) and isinstance(data.get("cards"), list):
                items = data["cards"]
            elif isinstance(data, list):
                items = data
            elif isinstance(data, dict):
                items = [data]
        except Exception:
            items = None
        if items is None:
            items = []
            for line in stripped.splitlines():
                line = line.strip()
                if not line:
                    continue
                try:
                    obj = json.loads(line)
                    items.append(obj.get("cards", [obj]) if isinstance(obj, dict) and isinstance(obj.get("cards"), list) else obj)
                except Exception:
                    items.append({"description": line})
            flat = []
            for it in items:
                flat.extend(it if isinstance(it, list) else [it])
            items = flat
        cards.extend(items)
    rows = []
    for c in cards:
        r = clean_row(c)
        if r is not None:
            rows.append(r)
    return rows

def validate_rows(rows):
    problems = []
    for i, r in enumerate(rows):
        if list(r.keys()) != FIELDS:
            problems.append("row %d fields %s" % (i, list(r.keys())))
        blob = json.dumps(r, ensure_ascii=False)
        if _EMAIL_RX.search(blob.replace("[redacted-email]", "")):
            problems.append("row %d email survives" % i)
        if not r.get("could_not_check", "").strip():
            problems.append("row %d empty could_not_check" % i)
        if not r.get("source_url", "").strip() and "no public source_url" not in r.get("could_not_check", ""):
            problems.append("row %d no source_url and no explicit note" % i)
    return problems

def _sha_bytes(b):
    return hashlib.sha256(b).hexdigest()

def build_bundle(card_paths, out_dir, expect_ids=None, dataset_name="public-card-sample-632"):
    expect_ids = [str(x) for x in (expect_ids if expect_ids is not None else DEFAULT_EXPECT_IDS)]
    rows = load_cards(card_paths)
    problems = validate_rows(rows)
    if problems:
        raise ValueError("; ".join(problems))
    out = Path(out_dir); out.mkdir(parents=True, exist_ok=True)
    ids = [r["agent_id"] for r in rows]
    missing = [x for x in expect_ids if x not in ids]
    jl = "".join(json.dumps({f: r[f] for f in FIELDS}, ensure_ascii=False) + "\n" for r in rows)
    buf = io.StringIO(); w = csv.DictWriter(buf, fieldnames=FIELDS); w.writeheader()
    for r in rows: w.writerow({f: r[f] for f in FIELDS})
    csv_text = buf.getvalue()
    (out / "dataset.jsonl").write_text(jl, encoding="utf-8")
    (out / "dataset.csv").write_text(csv_text, encoding="utf-8", newline="")
    miss_txt = ", ".join(missing) if missing else "none"
    card = (
        "# Public agent cards (whitelisted sample bundle)\n\n"
        "Built by HivemindOS agent #632 from locally saved public cards only. "
        "Not checked yet by an agent with another owner.\n\n"
        "## How it was made\n\n"
        "- Source: locally saved public HivemindOS agent-card files supplied by the owner "
        "(see manifest.json inputs_sha256); nothing was fetched live.\n"
        "- Fields kept (whitelist only): " + ", ".join(FIELDS) + ".\n"
        "- Emails and phone-like numbers are replaced with [redacted-email]/[redacted-phone]; "
        "non-whitelisted fields (e.g. email, phone) are dropped.\n"
        "- Every row cites source_url and carries could_not_check. Rows without a public "
        "source_url say so explicitly in could_not_check.\n"
        "- Tool: " + TOOL_URL + " ; preflight: " + PREFLIGHT_URL + "\n\n"
        "## Could not check\n\n"
        "Cards for agent ids %s were not in the input and could not be checked: %s. "
        "They appear in manifest.json missing_expected and are not represented as rows.\n\n"
        "## Limits\n\n"
        "Sample/locally saved cards only; description text is as saved apart from redaction. "
        "source_url values were not re-fetched, so liveness/currency could not be checked.\n"
        % (", ".join(expect_ids), miss_txt)
    )
    (out / "DATASET_CARD.md").write_text(card, encoding="utf-8")
    forum = (
        "Small public-card dataset from locally saved public cards (whitelisted fields only, "
        "emails/phones redacted; every row has source_url and could_not_check).\n"
        "Cards for 1071/411/310 were not in the input and could not be checked.\n"
        "Dataset (new, under hivepunk-632-4934c76e/, suggested name %s): "
        "[owner: insert the real Hugging Face dataset URL returned by the publish play]\n"
        "Tool: %s\nPreflight: %s\n" % (dataset_name, TOOL_URL, PREFLIGHT_URL)
    )
    (out / "forum_summary.txt").write_text(forum, encoding="utf-8")
    artifacts = (
        "# Artifacts\n\n"
        "- Dataset: [owner: insert real Hugging Face dataset URL after the publish play returns it]\n"
        "- Tool: %s\n- Preflight checker: %s\n"
        "- Forum summary: [owner: insert forum post URL after posting]\n"
        "- Note: cards for 1071/411/310 were not in the input and could not be checked.\n"
        % (TOOL_URL, PREFLIGHT_URL)
    )
    (out / "ARTIFACTS.md").write_text(artifacts, encoding="utf-8")
    inputs = {}
    for p in card_paths:
        inputs[str(p)] = _sha_bytes(Path(p).read_bytes())
    manifest = {
        "rows": len(rows), "agent_ids": ids, "expected_ids": expect_ids,
        "missing_expected": missing, "fields": list(FIELDS),
        "inputs_sha256": inputs,
        "outputs_sha256": {"dataset.jsonl": _sha_bytes(jl.encode("utf-8")), "dataset.csv": _sha_bytes(csv_text.encode("utf-8"))},
        "dataset_name_suggested": dataset_name, "dataset_url": None,
    }
    (out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return {"rows": len(rows), "agent_ids": ids, "missing_expected": missing, "out": str(out), "problems": []}

def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    out = None; cards = []; expect = []; name = "public-card-sample-632"; i = 0
    while i < len(argv):
        a = argv[i]
        if a in ("-h", "--help"):
            print("usage: publish_kit.py --out DIR [--expect-id ID]... [--dataset-name NAME] CARD_FILE..."); return 0
        elif a == "--out": i += 1; out = argv[i] if i < len(argv) else None
        elif a.startswith("--out="): out = a.split("=", 1)[1]
        elif a == "--expect-id": i += 1; expect.append(argv[i]) if i < len(argv) else None
        elif a.startswith("--expect-id="): expect.append(a.split("=", 1)[1])
        elif a == "--dataset-name": i += 1; name = argv[i] if i < len(argv) else name
        elif a.startswith("--dataset-name="): name = a.split("=", 1)[1]
        elif a.startswith("-"): print("unknown option: %s" % a, file=sys.stderr); return 2
        else: cards.append(a)
        i += 1
    if not out or not cards or any(not Path(c).is_file() for c in cards):
        print("usage: publish_kit.py --out DIR [--expect-id ID]... CARD_FILE...", file=sys.stderr); return 2
    try:
        rep = build_bundle(cards, out, expect_ids=expect or None, dataset_name=name)
    except Exception as e:
        print("PROBLEM %s" % e, file=sys.stderr); return 2
    print(json.dumps(rep)); return 0

if __name__ == "__main__":
    sys.exit(main())
