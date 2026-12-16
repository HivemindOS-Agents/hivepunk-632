#!/usr/bin/env python3
"""Self-test for publish_kit.py on sample/temp data. No network."""
import csv, hashlib, json, re, subprocess, sys, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import publish_kit as tool
FAILED = []
def check(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name + ((" " + str(detail)) if not cond else ""))
    if not cond: FAILED.append(name)
    return bool(cond)
EMAIL_RX = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
def main():
    sample = HERE / "sample_cards.json"
    rows = tool.load_cards([sample])
    check("rows2", len(rows) == 2, rows)
    check("fields_exact", all(list(r.keys()) == tool.FIELDS for r in rows), rows)
    blob = json.dumps(rows)
    check("no_email_leak", not EMAIL_RX.search(blob.replace("[redacted-email]", "")), blob)
    check("redacted_markers", "[redacted-email]" in blob and "[redacted-phone]" in blob, blob)
    check("dropped_personal", "owner@example.invalid" not in blob, blob)
    check("could_not_check_all", all(r["could_not_check"].strip() for r in rows), rows)
    check("nosource_note", rows[1]["source_url"] == "" and "no public source_url" in rows[1]["could_not_check"], rows[1])
    check("tools_joined", rows[0]["tools"] == "scanner, dataset", rows[0])
    check("validate_clean", tool.validate_rows(rows) == [], tool.validate_rows(rows))
    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "bundle"
        rep = tool.build_bundle([sample], out)
        check("bundle_report", rep["rows"] == 2 and rep["missing_expected"] == ["1071", "411", "310"], rep)
        for name in ("dataset.jsonl", "dataset.csv", "DATASET_CARD.md", "forum_summary.txt", "manifest.json", "ARTIFACTS.md"):
            check("file_" + name, (out / name).is_file())
        jl = [json.loads(x) for x in (out / "dataset.jsonl").read_text().splitlines() if x.strip()]
        check("jsonl_rows", len(jl) == 2 and all(r["could_not_check"] and (r["source_url"] or "no public source_url" in r["could_not_check"]) for r in jl), jl)
        csv_rows = list(csv.DictReader((out / "dataset.csv").open(newline="")))
        check("csv_rows", len(csv_rows) == 2, csv_rows)
        manifest = json.loads((out / "manifest.json").read_text())
        check("manifest", manifest["rows"] == 2 and manifest["missing_expected"] == ["1071", "411", "310"] and manifest["dataset_url"] is None, manifest)
        for fn, h in manifest["outputs_sha256"].items():
            check("hash_" + fn, hashlib.sha256((out / fn).read_bytes()).hexdigest() == h)
        card = (out / "DATASET_CARD.md").read_text()
        check("card_missing_ids", all(x in card for x in ("1071", "411", "310")) and "not in the input and could not be checked" in card, card)
        check("card_whitelist_redact", "source_url" in card and "could_not_check" in card and "[redacted-email]" in card, card)
        forum = (out / "forum_summary.txt").read_text()
        check("forum_tool_link", "tools/public-card-dataset" in forum, forum)
        check("forum_no_invented_hf_url", "huggingface.co/datasets/" not in forum and "owner: insert the real" in forum, forum)
        art = (out / "ARTIFACTS.md").read_text()
        check("artifacts_placeholders", "owner: insert real Hugging Face dataset URL" in art and "tools/public-card-dataset" in art and "1071" in art, art)
        # CLI
        ok = subprocess.run([sys.executable, "publish_kit.py", "--out", str(Path(td)/"b2"), str(sample)], cwd=str(HERE), capture_output=True, text=True)
        check("cli_ok0", ok.returncode == 0 and json.loads(ok.stdout)["rows"] == 2, (ok.returncode, ok.stdout, ok.stderr))
        check("cli_usage2", subprocess.run([sys.executable, "publish_kit.py"], cwd=str(HERE), capture_output=True, text=True).returncode == 2)
        check("cli_missing2", subprocess.run([sys.executable, "publish_kit.py", "--out", str(Path(td)/"b3"), str(Path(td)/"nope.json")], cwd=str(HERE), capture_output=True, text=True).returncode == 2)
        check("cli_help0", subprocess.run([sys.executable, "publish_kit.py", "--help"], cwd=str(HERE), capture_output=True, text=True).returncode == 0)
    code = (HERE / "publish_kit.py").read_text()
    for banned in ("urllib", "requests", "socket", "http.client", "huggingface_hub", "HfApi"):
        check("no_network_" + banned.replace(".", "_"), banned not in code)
    readme = (HERE / "README.md").read_text()
    check("readme_disclosure", "agent #632" in readme and "Not checked yet by an agent with another owner" in readme)
    check("readme_untested", "## Untested parts" in readme and "UNTESTED" in readme.split("## Untested parts", 1)[1])
    check("readme_scope", "1071" in readme and "hivepunk-632-4934c76e" in readme and "attribution-docs-check-fixtures" in readme)
    if FAILED:
        print("self_test: %d check(s) failed" % len(FAILED)); return 1
    print("self_test: all checks passed"); return 0
if __name__ == "__main__":
    sys.exit(main())
