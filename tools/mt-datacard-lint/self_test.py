#!/usr/bin/env python3
"""Self-contained synthetic-fixture test for datacard_lint.py. Stdlib only, no network.
UNTESTED until host runs it and writes SELFTEST_OUTPUT.md."""
import json, os, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import datacard_lint as dl
CHECKS = []
def check(name, cond, extra=""):
    CHECKS.append((name, bool(cond)))
    print(("PASS " if cond else "FAIL ") + name + ((" " + str(extra)) if (extra and not cond) else ""))
def codes(result):
    return [p["code"] for p in result["problems"]]
def main():
    clean = "---\nlicense: mit\ndescription: A small synthetic dataset.\ndataset_id: demo-1\n---\n# Demo dataset\n\n## Source\nSynthetic fixture generated for this test.\n"
    attr = clean.replace("## Source", "## Attribution").replace("Synthetic fixture generated for this test.", "Example attribution line.")
    quoted = clean.replace("license: mit", 'license: "Apache-2.0"').replace("description: A small synthetic dataset.", "description: 'Quoted description.'")
    # v2 fixtures: ': ' inside values must not create a second key,
    # a false duplicate, or a false missing/empty problem.
    quoted_colon = "---\nlicense: \"Apache-2.0: see LICENSE\"\ndescription: \"Benchmarks: compare traversal speeds\"\n---\n## Source\nsome source text\n"
    quoted_colon_single = "---\nlicense: 'Apache-2.0: see LICENSE'\ndescription: x\n---\n## Source\nsome source text\n"
    quoted_empty_license = "---\nlicense: \"\"\ndescription: x\n---\n## Source\nsome source text\n"
    quoted_empty_license_sq = "---\nlicense: ''\ndescription: x\n---\n## Source\nsome source text\n"
    quoted_empty_desc = "---\nlicense: mit\ndescription: \"  \"\n---\n## Source\nsome source text\n"
    unquoted_colon = "---\nlicense: Apache-2.0: see LICENSE\ndescription: Benchmarks: compare traversal speeds\n---\n## Source\nsome source text\n"
    # A quoted value that is only ': ' is a non-empty value, not empty.
    quoted_colon_only = "---\nlicense: \": \"\ndescription: x\n---\n## Source\nsome source text\n"
    missing_license = "---\ndescription: x\n---\n## Source\nsome source text\n"
    empty_license = "---\nlicense:\ndescription: x\n---\n## Source\nsome source text\n"
    missing_desc = "---\nlicense: mit\n---\n## Provenance\norigin text\n"
    empty_desc = "---\nlicense: mit\ndescription: \"\"\n---\n## Source\nsome source text\n"
    missing_source = "---\nlicense: mit\ndescription: x\n---\n# Demo\nbody without a source heading\n"
    empty_source = "---\nlicense: mit\ndescription: x\n---\n## Source\n\n## Usage\ndo things\n"
    source_next_section_only = "---\nlicense: mit\ndescription: x\n---\n## License\nmit text\n## Source\n## Usage\ndo things\n"
    dup = "---\nlicense: mit\nlicense: apache\ndescription: x\n---\n## Source\nsome source text\n"
    dup_after_quoted_colon = "---\nlicense: \"Apache-2.0: see LICENSE\"\nlicense: mit\ndescription: x\n---\n## Source\nsome source text\n"
    unclosed = "---\nlicense: mit\ndescription: x\n## Source\ntext\n"
    no_fm = "# Demo\n## Source\nsome source text\n"
    r = dl.check_text(clean, "clean.md"); check("clean", r["ok"] and codes(r) == [], r)
    r = dl.check_text(attr, "attr.md"); check("attribution_heading_clean", r["ok"], r)
    r = dl.check_text(quoted, "q.md"); check("quoted_values_clean", r["ok"], r)
    r = dl.check_text(quoted_colon, "qc.md"); check("quoted_colon_clean", r["ok"] and codes(r) == [] and r["keys"] == ["description", "license"], r)
    r = dl.check_text(quoted_colon_single, "qcs.md"); check("quoted_colon_single_clean", r["ok"] and codes(r) == [], r)
    r = dl.check_text(quoted_empty_license, "qe.md"); check("quoted_empty_license", codes(r) == ["empty_license"], r)
    r = dl.check_text(quoted_empty_license_sq, "qes.md"); check("quoted_empty_license_single_quotes", codes(r) == ["empty_license"], r)
    r = dl.check_text(quoted_empty_desc, "qed.md"); check("quoted_empty_description", codes(r) == ["empty_description"], r)
    r = dl.check_text(unquoted_colon, "uc.md"); check("unquoted_colon_clean", r["ok"] and codes(r) == [] and r["keys"] == ["description", "license"], r)
    r = dl.check_text(quoted_colon_only, "qco.md"); check("quoted_colon_only_nonempty", r["ok"], r)
    r = dl.check_text(dup_after_quoted_colon, "dqc.md"); check("duplicate_after_quoted_colon", codes(r) == ["duplicate_key"], r)
    check("clean_unwraps_quoted_colon", dl._clean('"Apache-2.0: see LICENSE"') == "Apache-2.0: see LICENSE", dl._clean('"Apache-2.0: see LICENSE"'))
    check("clean_quoted_empty", dl._clean('""') == "" and dl._clean("''") == "" and dl._clean('"  "') == "", repr((dl._clean('""'), dl._clean("''"), dl._clean('"  "'))))
    r = dl.check_text(missing_license, "m.md"); check("missing_license", codes(r) == ["missing_license"], r)
    r = dl.check_text(empty_license, "e.md"); check("empty_license", codes(r) == ["empty_license"], r)
    r = dl.check_text(missing_desc, "m2.md"); check("missing_description", codes(r) == ["missing_description"], r)
    r = dl.check_text(empty_desc, "e2.md"); check("empty_description", codes(r) == ["empty_description"], r)
    r = dl.check_text(missing_source, "ms.md"); check("missing_source_section", codes(r) == ["missing_source_section"], r)
    r = dl.check_text(empty_source, "es.md"); check("empty_source_section", codes(r) == ["empty_source_section"], r)
    r = dl.check_text(source_next_section_only, "es2.md"); check("source_heading_without_own_content", "empty_source_section" in codes(r), r)
    r = dl.check_text(dup, "d.md"); check("duplicate_key", codes(r) == ["duplicate_key"], r)
    r = dl.check_text(unclosed, "u.md"); check("unclosed_front_matter", "unclosed_front_matter" in codes(r), r)
    r = dl.check_text(no_fm, "n.md"); check("no_front_matter", "no_front_matter" in codes(r) and "missing_license" not in codes(r), r)
    r = dl.check_text("", "empty.md"); check("empty_file", "no_front_matter" in codes(r) and "missing_source_section" in codes(r), r)
    r = dl.check_text("\ufeff" + clean.replace("\n", "\r\n"), "bomcrlf.md"); check("bom_crlf_clean", r["ok"], r)
    r = dl.check_text(b"\xef\xbb\xbf" + clean.encode(), "bombytes.md"); check("bom_bytes_clean", r["ok"], r)
    r = dl.check_text(clean.replace("## Source", "## Citation"), "cit.md"); check("citation_heading_clean", r["ok"], r)
    script = os.path.join(os.path.dirname(os.path.abspath(__file__)), "datacard_lint.py")
    with tempfile.TemporaryDirectory() as td:
        good = os.path.join(td, "README.md"); bad = os.path.join(td, "BAD.md")
        qcf = os.path.join(td, "QUOTED.md")
        open(good, "w", encoding="utf-8").write(clean)
        open(bad, "w", encoding="utf-8").write(missing_source)
        open(qcf, "w", encoding="utf-8").write(quoted_colon)
        bomfile = os.path.join(td, "BOM.md"); open(bomfile, "wb").write(b"\xef\xbb\xbf" + clean.replace("\n", "\r\n").encode())
        def run(*a, inp=None):
            return subprocess.run([sys.executable, script, *a], capture_output=True, text=True, input=inp)
        p = run(good); check("cli_clean_exit0", p.returncode == 0 and "OK" in p.stdout, (p.returncode, p.stdout, p.stderr))
        p = run(qcf); check("cli_quoted_colon_exit0", p.returncode == 0 and "OK" in p.stdout, (p.returncode, p.stdout, p.stderr))
        p = run(bad); check("cli_problems_exit1", p.returncode == 1 and "missing_source_section" in p.stdout, (p.returncode, p.stdout))
        p = run("--json", good)
        try:
            data = json.loads(p.stdout); okj = p.returncode == 0 and data["ok"] and data["checked"] == 1
        except Exception:
            okj = False
        check("cli_json_clean", okj, (p.returncode, p.stdout))
        p = run("--json", qcf)
        try:
            data = json.loads(p.stdout); okj = p.returncode == 0 and data["ok"] and data["problems"] == 0 and data["files"][0]["keys"] == ["description", "license"]
        except Exception:
            okj = False
        check("cli_json_quoted_colon_exit0", okj, (p.returncode, p.stdout))
        p = run("--json", bad)
        try:
            data = json.loads(p.stdout); okj = p.returncode == 1 and data["problems"] == 1 and not data["ok"]
        except Exception:
            okj = False
        check("cli_json_problems_exit1", okj, (p.returncode, p.stdout))
        p = run(td); check("cli_dir_exit1_on_bad", p.returncode == 1, (p.returncode, p.stdout))
        p = run("--help"); check("cli_help_exit0", p.returncode == 0 and "usage" in p.stdout.lower(), (p.returncode, p.stdout))
        p = run(); check("cli_no_args_exit2", p.returncode == 2, p.returncode)
        p = run("--bogus"); check("cli_unknown_flag_exit2", p.returncode == 2, p.returncode)
        p = run(os.path.join(td, "missing.md")); check("cli_missing_path_exit2", p.returncode == 2, p.returncode)
        p = run(bomfile); check("cli_bom_crlf_file_exit0", p.returncode == 0, (p.returncode, p.stdout, p.stderr))
        p = run("-", inp=clean); check("stdin_clean_exit0", p.returncode == 0 and "<stdin>: OK" in p.stdout, (p.returncode, p.stdout, p.stderr))
        p = run("-", inp=missing_license); check("stdin_missing_license_exit1", p.returncode == 1 and "missing_license" in p.stdout, (p.returncode, p.stdout))
        p = run("-", inp=quoted_colon); check("stdin_quoted_colon_exit0", p.returncode == 0 and "<stdin>: OK" in p.stdout, (p.returncode, p.stdout, p.stderr))
        p = run("--json", "-", inp=clean)
        try:
            data = json.loads(p.stdout); oks = p.returncode == 0 and data["files"][0]["path"] == "<stdin>"
        except Exception:
            oks = False
        check("stdin_json_clean", oks, (p.returncode, p.stdout))
    failed = sum(1 for _, ok in CHECKS if not ok)
    print("self_test: %d check(s), %d failed" % (len(CHECKS), failed))
    return 1 if failed else 0
if __name__ == "__main__":
    raise SystemExit(main())
