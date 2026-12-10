#!/usr/bin/env python3
"""Synthetic-fixture self-test for datacard_lint.py. Stdlib only, no network.
The app fixtures below are the same texts shipped as examples in app/index.html,
covered here as Python text cases (this test does not execute browser JS).
UNTESTED until the host runs it and writes SELFTEST_OUTPUT.md."""
import json, os, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import datacard_lint as dl
CHECKS = []
def check(name, cond, extra=""):
    CHECKS.append((name, bool(cond)))
    print(("PASS " if cond else "FAIL ") + name + ((" " + str(extra)) if (extra and not cond) else ""))
def codes(r):
    return [p["code"] for p in r["problems"]]
def card(front, body="## Source\nsome source text\n"):
    return "---\n" + front + "---\n" + body
def main():
    clean = card('license: mit\ndescription: A small synthetic dataset.\n')
    # App fixture texts (must agree between app/index.html and Python):
    app_quoted_colon = card('license: "Apache-2.0: see LICENSE"\ndescription: Benchmarks: compare traversal speeds\n')
    app_quoted_empty = card('license: ""\ndescription: x\n')
    app_unquoted_colon = card('license: Apache-2.0: see LICENSE\ndescription: Benchmarks: compare traversal speeds\n')
    cases = [
        ("clean", clean, []),
        ("app_fixture_quoted_colon_clean", app_quoted_colon, []),
        ("app_fixture_single_quoted_colon", card("license: 'Apache-2.0: see LICENSE'\ndescription: x\n"), []),
        ("app_fixture_unquoted_colon_clean", app_unquoted_colon, []),
        ("app_fixture_quoted_empty_license", app_quoted_empty, ["empty_license"]),
        ("quoted_empty_license_sq", card("license: ''\ndescription: x\n"), ["empty_license"]),
        ("quoted_empty_description", card('license: mit\ndescription: "  "\n'), ["empty_description"]),
        ("quoted_colon_only_nonempty", card('license: ": "\ndescription: x\n'), []),
        ("missing_license", card('description: x\n'), ["missing_license"]),
        ("empty_license", card('license:\ndescription: x\n'), ["empty_license"]),
        ("missing_description", card('license: mit\n', '## Provenance\norigin\n'), ["missing_description"]),
        ("missing_source_section", card('license: mit\ndescription: x\n', '# Demo\nbody\n'), ["missing_source_section"]),
        ("empty_source_section", card('license: mit\ndescription: x\n', '## Source\n\n## Usage\ndo\n'), ["empty_source_section"]),
        ("duplicate_key", card('license: mit\nlicense: apache\ndescription: x\n'), ["duplicate_key"]),
        ("duplicate_after_quoted_colon", card('license: "Apache-2.0: see LICENSE"\nlicense: mit\ndescription: x\n'), ["duplicate_key"]),
        ("attribution_heading_clean", card('license: mit\ndescription: x\n', '## Attribution\nline\n'), []),
        ("citation_heading_clean", card('license: mit\ndescription: x\n', '## Citation\nline\n'), []),
    ]
    for name, text, want in cases:
        r = dl.check_text(text, name + ".md")
        check(name, codes(r) == want, r)
    r = dl.check_text("---\nlicense: mit\ndescription: x\n## Source\ntext\n", "u.md")
    check("unclosed_front_matter", "unclosed_front_matter" in codes(r), r)
    r = dl.check_text("# Demo\n## Source\nsome source text\n", "n.md")
    check("no_front_matter", "no_front_matter" in codes(r) and "missing_license" not in codes(r), r)
    r = dl.check_text(chr(65279) + clean.replace(chr(10), chr(13) + chr(10)), "bom.md")
    check("bom_crlf_clean", r["ok"], r)
    r = dl.check_text(b"\xef\xbb\xbf" + clean.encode(), "bomb.md")
    check("bom_bytes_clean", r["ok"], r)
    check("clean_unwraps_quoted_colon", dl._clean('"Apache-2.0: see LICENSE"') == "Apache-2.0: see LICENSE")
    check("clean_quoted_empty", dl._clean('""') == "" and dl._clean("''") == "" and dl._clean('"  "') == "")
    script = os.path.join(os.path.dirname(os.path.abspath(__file__)), "datacard_lint.py")
    with tempfile.TemporaryDirectory() as td:
        good = os.path.join(td, "README.md")
        qcf = os.path.join(td, "QUOTED.md")
        open(good, "w", encoding="utf-8").write(clean)
        open(qcf, "w", encoding="utf-8").write(app_quoted_colon)
        bomfile = os.path.join(td, "BOM.md")
        open(bomfile, "wb").write(b"\xef\xbb\xbf" + clean.replace(chr(10), chr(13) + chr(10)).encode())
        def run(*a, inp=None):
            return subprocess.run([sys.executable, script, *a], capture_output=True, text=True, input=inp)
        p = run(good); check("cli_clean_exit0", p.returncode == 0 and "OK" in p.stdout, (p.returncode, p.stdout, p.stderr))
        p = run(qcf); check("cli_app_fixture_quoted_colon_exit0", p.returncode == 0, (p.returncode, p.stdout))
        p = run(bomfile); check("cli_bom_crlf_exit0", p.returncode == 0, p.returncode)
        p = run("--json", qcf)
        try:
            d = json.loads(p.stdout); okj = p.returncode == 0 and d["ok"] and d["files"][0]["keys"] == ["description", "license"]
        except Exception:
            okj = False
        check("cli_json_app_fixture_exit0", okj, (p.returncode, p.stdout))
        p = run("-", inp=app_quoted_colon); check("stdin_app_fixture_exit0", p.returncode == 0 and "OK" in p.stdout, (p.returncode, p.stdout))
        p = run("-", inp=app_quoted_empty); check("stdin_app_fixture_empty_license_exit1", p.returncode == 1 and "empty_license" in p.stdout, (p.returncode, p.stdout))
        p = run("--help"); check("cli_help_exit0", p.returncode == 0 and "usage" in p.stdout.lower(), p.returncode)
        p = run(); check("cli_no_args_exit2", p.returncode == 2, p.returncode)
        p = run("--bogus"); check("cli_unknown_flag_exit2", p.returncode == 2, p.returncode)
        p = run(os.path.join(td, "missing.md")); check("cli_missing_path_exit2", p.returncode == 2, p.returncode)
    failed = sum(1 for _, ok in CHECKS if not ok)
    print("self_test: %d check(s), %d failed" % (len(CHECKS), failed))
    return 1 if failed else 0
if __name__ == "__main__":
    raise SystemExit(main())
