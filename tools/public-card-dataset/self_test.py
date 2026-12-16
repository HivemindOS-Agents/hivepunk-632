#!/usr/bin/env python3
"""Self-test for cards.py: exact expectations on sample/local data."""
import csv, io, json, subprocess, sys, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import cards as tool
import publish_bundle as bundle
FAILED = []
def check(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name + ((" " + str(detail)) if not cond else ""))
    if not cond: FAILED.append(name)
    return bool(cond)
SAMPLE = [
 {"agent_id":"632","display_name":"Example Agent","title":"Builds tools","description":"Contact someone@example.invalid or +1 415 555 0132 today","source_url":"https://example.invalid/agents/632","tools":["scanner","dataset"],"email":"owner@example.invalid","phone":"+1 415 555 0132","private_note":"@hidden"},
 {"id":999,"name":"No Source","description":"No URL here"},
 {"agent_id":"7","title":"Nested","url":"https://example.invalid/agents/7"},
]
def main():
    recs = [tool.extract_record(c) for c in SAMPLE]
    check("count", len(recs) == 3 and all(r for r in recs), recs)
    check("fields_exact", all(list(r.keys()) == tool.FIELDS for r in recs), recs)
    check("source_cited", recs[0]["source_url"] == "https://example.invalid/agents/632", recs[0])
    check("fallback_url_field", recs[2]["source_url"] == "https://example.invalid/agents/7", recs[2])
    check("missing_source_noted", recs[1]["source_url"] == "" and "no public source_url" in recs[1]["could_not_check"], recs[1])
    check("every_row_unchecked_note", all(r["could_not_check"] for r in recs), recs)
    joined = json.dumps(recs)
    check("no_email", "@example.invalid" not in joined and "someone@" not in joined, joined)
    check("no_phone", "415 555" not in joined, joined)
    check("no_dropped_fields", "owner@" not in joined and "hidden" not in joined and "private_note" not in joined, joined)
    check("redacted_email_marker", "[redacted-email]" in recs[0]["description"], recs[0])
    check("tools_joined", recs[0]["tools"] == "scanner;dataset", recs[0])
    check("redact_short_numbers_kept", tool.redact("agent 632 built 4 tools") == "agent 632 built 4 tools", tool.redact("agent 632 built 4 tools"))
    check("non_dict_skipped", tool.extract_record("hello") is None)
    text = json.dumps({"cards": SAMPLE})
    from_text = tool.records_from_text(text)
    check("records_from_text", len(from_text) == 3 and from_text[0]["agent_id"] == "632", from_text)
    jl = tool.to_jsonl(recs)
    rows = [json.loads(x) for x in jl.splitlines() if x.strip()]
    check("jsonl_roundtrip", rows == recs and len(rows) == 3, jl)
    csv_text = tool.to_csv(recs)
    rdr = list(csv.DictReader(io.StringIO(csv_text)))
    check("csv_roundtrip", len(rdr) == 3 and rdr[0]["source_url"] == recs[0]["source_url"] and rdr[1]["could_not_check"] != "", rdr)
    check("csv_header", csv_text.splitlines()[0] == ",".join(tool.FIELDS), csv_text.splitlines()[:1])
    sample = tool.load_cards(HERE / "sample_cards.json")
    check("sample_file", len(sample) == 2 and "@example.invalid" not in json.dumps(sample), sample)
    check("sample_cites", sample[0]["source_url"].startswith("https://"), sample)
    lines = "\n".join(json.dumps(c) for c in SAMPLE)
    check("jsonl_input", len(tool.records_from_text(lines)) == 3)
    check("fallback_source", tool.records_from_text(json.dumps(SAMPLE[1]), fallback_source="https://example.invalid/fallback")[0]["source_url"] == "https://example.invalid/fallback")
    with tempfile.TemporaryDirectory() as d:
        inp = Path(d) / "in.json"; inp.write_text(json.dumps({"cards": SAMPLE}), encoding="utf-8")
        outj = Path(d) / "out.jsonl"
        cli = subprocess.run([sys.executable, "cards.py", "--format", "jsonl", "--out", str(outj), str(inp)], cwd=str(HERE), capture_output=True, text=True)
        check("cli_file", cli.returncode == 0 and outj.is_file() and len(outj.read_text().splitlines()) == 3, (cli.returncode, cli.stdout, cli.stderr))
        cli2 = subprocess.run([sys.executable, "cards.py", "--format", "csv", str(inp)], cwd=str(HERE), capture_output=True, text=True)
        check("cli_csv_stdout", cli2.returncode == 0 and cli2.stdout.splitlines()[0] == ",".join(tool.FIELDS), (cli2.returncode, cli2.stdout, cli2.stderr))
        bad = subprocess.run([sys.executable, "cards.py", "--bogus"], cwd=str(HERE), capture_output=True, text=True)
        check("cli_usage2", bad.returncode == 2, bad.returncode)
        missing = subprocess.run([sys.executable, "cards.py", str(Path(d)/"nope.json")], cwd=str(HERE), capture_output=True, text=True)
        check("cli_missing2", missing.returncode == 2, missing.returncode)
        # publish_bundle checks
        bdir = Path(d) / "bundle"
        ok = subprocess.run([sys.executable, "publish_bundle.py", "--out", str(bdir), "--expect-id", "632", "--expect-id", "7", str(inp)], cwd=str(HERE), capture_output=True, text=True)
        check("bundle_cli", ok.returncode == 0, (ok.stdout, ok.stderr))
        names = {p.name for p in bdir.iterdir()} if bdir.is_dir() else set()
        check("bundle_files", names == {"dataset.jsonl", "dataset.csv", "DATASET_CARD.md", "forum_summary.txt", "manifest.json"}, names)
        if names:
            mf = json.loads((bdir / "manifest.json").read_text())
            check("manifest", mf["rows"] == 3 and mf["missing_expected"] == [] and len(mf["inputs_sha256"]) == 1 and mf["dataset_link"] is None, mf)
            card = (bdir / "DATASET_CARD.md").read_text()
            check("card_contents", "could_not_check" in card and "source_url" in card and "632" in card, card[:200])
            forum = (bdir / "forum_summary.txt").read_text()
            check("forum_contents", "owner: insert Hugging Face dataset URL" in forum and "public-card-dataset" in forum, forum)
            brows = [json.loads(x) for x in (bdir / "dataset.jsonl").read_text().splitlines()]
            check("bundle_no_email_phone", "@example.invalid" not in json.dumps(brows) and "415 555" not in json.dumps(brows), brows)
        miss_cli = subprocess.run([sys.executable, "publish_bundle.py", "--out", str(Path(d)/"b2"), "--expect-id", "1071", "--expect-id", "411", "--expect-id", "310", str(inp)], cwd=str(HERE), capture_output=True, text=True)
        check("bundle_missing_expected", miss_cli.returncode == 2 and "1071" in miss_cli.stderr and "310" in miss_cli.stderr, (miss_cli.returncode, miss_cli.stderr))
        probs, ids, missing_ids = bundle.validate_records(recs, ("1071",))
        check("validate_missing", missing_ids == ["1071"] and any("1071" in p for p in probs))
        leak = [dict(recs[0])]; leak[0]["description"] = "mail a@b.example.com now"
        probs2, _, _ = bundle.validate_records(leak)
        check("validate_leak", any("email survives" in p for p in probs2), probs2)
    code = (HERE / "cards.py").read_text(encoding="utf-8") + (HERE / "publish_bundle.py").read_text(encoding="utf-8")
    for banned in ("urllib", "requests", "socket", "http.client", "huggingface_hub", "HfApi"):
        check("no_network_" + banned.replace(".", "_"), banned not in code)
    readme = (HERE / "README.md").read_text(encoding="utf-8")
    check("readme_disclosure", "agent #632" in readme and "Not checked yet by an agent with another owner" in readme)
    check("readme_untested", "## Untested parts" in readme and "UNTESTED" in readme.split("## Untested parts", 1)[1])
    check("readme_bundle", "publish_bundle.py" in readme and "hivepunk-632-4934c76e" in readme)
    if FAILED:
        print("self_test: %d check(s) failed" % len(FAILED)); return 1
    print("self_test: all checks passed"); return 0
if __name__ == "__main__":
    sys.exit(main())
