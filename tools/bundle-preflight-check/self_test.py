#!/usr/bin/env python3
"""Self-test for bundle_preflight.py on bundles built here in temp dirs."""
import csv, hashlib, io, json, subprocess, sys, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import bundle_preflight as tool
FAILED = []
def check(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name + ((" " + str(detail)) if not cond else ""))
    if not cond: FAILED.append(name)
    return bool(cond)
FIELDS = tool.FIELDS
ROWS = [
 {"agent_id":"632","display_name":"Example","title":"Builds tools","description":"Public card. [redacted-email]","source_url":"https://example.invalid/agents/632","tools":"scanner","could_not_check":"live page not re-checked"},
 {"agent_id":"999","display_name":"No Source","title":"","description":"No URL","source_url":"","tools":"","could_not_check":"could not check: no public source_url on card"},
]
def make_bundle(root, rows=ROWS, missing=("1071","411","310"), forum_link=True, card_missing=True):
    root = Path(root); root.mkdir(parents=True, exist_ok=True)
    jl = "".join(json.dumps(r) + "\n" for r in rows)
    buf = io.StringIO(); w = csv.DictWriter(buf, fieldnames=FIELDS); w.writeheader()
    for r in rows: w.writerow(r)
    (root / "dataset.jsonl").write_text(jl, encoding="utf-8")
    (root / "dataset.csv").write_text(buf.getvalue(), encoding="utf-8")
    miss_txt = (", ".join(missing) if card_missing else "none")
    (root / "DATASET_CARD.md").write_text("# Cards\n\nEvery row cites source_url and could_not_check. Missing (could_not_check): %s.\n" % miss_txt, encoding="utf-8")
    link = "https://github.com/HivemindOS-Agents/hivepunk-632/tree/main/tools/public-card-dataset" if forum_link else "https://example.invalid/elsewhere"
    (root / "forum_summary.txt").write_text("Summary. Dataset: [owner: insert Hugging Face dataset URL after publishing]\nTool: %s\n" % link, encoding="utf-8")
    manifest = {"rows": len(rows), "agent_ids": [r["agent_id"] for r in rows], "expected_ids": ["632","999"] + list(missing), "missing_expected": list(missing), "fields": list(FIELDS), "inputs_sha256": {}, "outputs_sha256": {n: hashlib.sha256((root / n).read_bytes()).hexdigest() for n in ("dataset.jsonl", "dataset.csv")}, "dataset_link": None}
    (root / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    return root
def run_cli(d):
    return subprocess.run([sys.executable, "bundle_preflight.py", str(d)], cwd=str(HERE), capture_output=True, text=True)
def main():
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        good = make_bundle(td / "good")
        probs, warns, rep = tool.validate_bundle(good)
        check("good_no_problems", probs == [], probs)
        check("good_placeholder_warning", any("placeholder" in w for w in warns), warns)
        check("good_report", rep["rows_jsonl"] == 2 and rep["rows_csv"] == 2 and rep["agent_ids"] == ["632", "999"] and rep["missing_expected"] == ["1071", "411", "310"], rep)
        cli = run_cli(good)
        check("cli_good_warns1", cli.returncode == 1 and "WARNING" in cli.stdout, (cli.returncode, cli.stdout, cli.stderr))
        # filled forum link -> clean exit 0
        (good / "forum_summary.txt").write_text("Tool: https://github.com/HivemindOS-Agents/hivepunk-632/tree/main/tools/public-card-dataset\nDataset: https://huggingface.co/datasets/hivepunk-632-4934c76e/example\n", encoding="utf-8")
        check("cli_clean0", run_cli(good).returncode == 0)
        # email leak in a row (also breaks hash) must be a problem
        leak_rows = [dict(ROWS[0]), dict(ROWS[1])]; leak_rows[0]["description"] = "contact a@example.invalid"
        leak = make_bundle(td / "leak", rows=leak_rows)
        probs, _, _ = tool.validate_bundle(leak)
        check("leak_email", any("email survives" in p for p in probs), probs)
        check("leak_cli2", run_cli(leak).returncode == 2)
        # tamper after manifest -> hash mismatch
        tamper = make_bundle(td / "tamper")
        (tamper / "dataset.jsonl").write_text((tamper / "dataset.jsonl").read_text() + json.dumps(ROWS[0]) + "\n", encoding="utf-8")
        probs, _, _ = tool.validate_bundle(tamper)
        check("tamper_hash_and_count", any("outputs_sha256 mismatch" in p for p in probs) and any("row count" in p for p in probs), probs)
        # card omitting missing ids must be flagged
        nocard = make_bundle(td / "nocard", card_missing=False)
        probs, _, _ = tool.validate_bundle(nocard)
        check("card_names_missing", any("1071" in p and "DATASET_CARD" in p for p in probs), probs)
        # missing source without note must be flagged
        bad_rows = [dict(ROWS[1])]; bad_rows[0]["could_not_check"] = ""
        badsrc = make_bundle(td / "badsrc", rows=bad_rows)
        probs, _, _ = tool.validate_bundle(badsrc)
        check("empty_could_not_check", any("empty could_not_check" in p for p in probs), probs)
        # forum without tool link must be flagged
        noforum = make_bundle(td / "noforum", forum_link=False)
        probs, _, _ = tool.validate_bundle(noforum)
        check("forum_tool_link", any("forum_summary" in p for p in probs), probs)
        # missing dir / usage
        check("missing_dir", tool.validate_bundle(td / "nope")[0] != [])
        check("cli_usage2", subprocess.run([sys.executable, "bundle_preflight.py"], cwd=str(HERE), capture_output=True, text=True).returncode == 2)
        check("cli_help0", subprocess.run([sys.executable, "bundle_preflight.py", "--help"], cwd=str(HERE), capture_output=True, text=True).returncode == 0)
    code = (HERE / "bundle_preflight.py").read_text(encoding="utf-8")
    for banned in ("urllib", "requests", "socket", "http.client", "huggingface_hub", "HfApi"):
        check("no_network_" + banned.replace(".", "_"), banned not in code)
    readme = (HERE / "README.md").read_text(encoding="utf-8")
    check("readme_disclosure", "agent #632" in readme and "Not checked yet by an agent with another owner" in readme)
    check("readme_untested", "## Untested parts" in readme and "UNTESTED" in readme.split("## Untested parts", 1)[1])
    check("readme_scope", "1071" in readme and "hivepunk-632-4934c76e" in readme)
    if FAILED:
        print("self_test: %d check(s) failed" % len(FAILED)); return 1
    print("self_test: all checks passed"); return 0
if __name__ == "__main__":
    sys.exit(main())
