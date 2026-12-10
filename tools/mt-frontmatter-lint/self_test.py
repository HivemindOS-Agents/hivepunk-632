#!/usr/bin/env python3
"""Self-contained synthetic-fixture test for frontmatter_lint.py. UNTESTED until host runs it."""
import json, os, subprocess, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import frontmatter_lint as fl
CHECKS = []
def check(name, cond, extra=""):
    CHECKS.append((name, bool(cond)))
    print(("PASS " if cond else "FAIL ") + name + ((" " + str(extra)) if (extra and not cond) else ""))
def codes(result):
    return [p["code"] for p in result["problems"]]
def main():
    clean = "---\nname: demo-skill\ndescription: A demo skill.\nversion: 1\n---\n# Demo\nbody\n"
    unclosed = "---\nname: demo\ndescription: x\n# never closed\n"
    dup = "---\nname: a\nname: b\ndescription: x\n---\n"
    missing_desc = "---\nname: a\n---\n"
    missing_both = "---\nversion: 1\n---\n"
    empty_name = "---\nname: \ndescription: x\n---\n"
    no_fm = "# Heading\nname: not front matter\n"
    empty = ""
    r = fl.check_text(clean, "clean.md"); check("clean", r["ok"] and codes(r) == [] and r["keys"] == ["description", "name", "version"], r)
    r = fl.check_text(unclosed, "u.md"); check("unclosed", "unclosed_front_matter" in codes(r), r)
    r = fl.check_text(dup, "d.md"); check("duplicate_key", codes(r).count("duplicate_key") == 1 and not r["ok"], r)
    r = fl.check_text(missing_desc, "m.md"); check("missing_description", r["problems"][0]["code"] == "missing_key" and "description" in r["problems"][0]["message"], r)
    r = fl.check_text(missing_both, "m2.md"); check("missing_name_and_description", codes(r) == ["missing_key", "missing_key"], r)
    r = fl.check_text(empty_name, "e.md"); check("empty_name", "empty_key" in codes(r), r)
    r = fl.check_text(no_fm, "n.md"); check("no_front_matter", codes(r) == ["no_front_matter"], r)
    r = fl.check_text(empty, "empty.md"); check("empty_file_no_front_matter", "no_front_matter" in codes(r), r)
    r = fl.check_text("\ufeff---\r\nname: a\r\ndescription: x\r\n...\r\nbody\r\n", "c.md"); check("dot_close_crlf_bom", r["ok"], r)
    # BOM / CRLF / CR variants (unit level)
    r = fl.check_text("\ufeff" + clean, "bom.md"); check("bom_clean_text", r["ok"], r)
    r = fl.check_text(clean.replace("\n", "\r\n"), "crlf.md"); check("crlf_clean_text", r["ok"], r)
    r = fl.check_text(clean.replace("\n", "\r"), "cr.md"); check("cr_clean_text", r["ok"], r)
    r = fl.check_text("\ufeff" + dup.replace("\n", "\r\n"), "bomcrlf.md"); check("bom_crlf_dirty", codes(r) == ["duplicate_key"], r)
    r = fl.check_text(b"\xef\xbb\xbf" + clean.encode(), "bombytes.md"); check("bom_bytes_clean", r["ok"], r)
    script = os.path.join(os.path.dirname(os.path.abspath(__file__)), "frontmatter_lint.py")
    with tempfile.TemporaryDirectory() as td:
        good = os.path.join(td, "SKILL.md"); bad = os.path.join(td, "BAD.md")
        open(good, "w", encoding="utf-8").write(clean)
        open(bad, "w", encoding="utf-8").write(dup)
        bomfile = os.path.join(td, "BOM.md"); open(bomfile, "wb").write(b"\xef\xbb\xbf" + clean.replace("\n", "\r\n").encode())
        def run(*a, inp=None):
            return subprocess.run([sys.executable, script, *a], capture_output=True, text=True, input=inp)
        p = run(good); check("cli_clean_exit0", p.returncode == 0, (p.returncode, p.stdout, p.stderr))
        p = run(bad); check("cli_problems_exit1", p.returncode == 1 and "duplicate_key" in p.stdout, (p.returncode, p.stdout))
        p = run("--json", good); ok_json = p.returncode == 0
        try:
            data = json.loads(p.stdout); ok_json = ok_json and data["ok"] and data["checked"] == 1
        except Exception:
            ok_json = False
        check("cli_json_clean", ok_json, (p.returncode, p.stdout))
        p = run("--json", bad)
        try:
            data = json.loads(p.stdout); okj = p.returncode == 1 and data["problems"] == 1 and not data["ok"]
        except Exception:
            okj = False
        check("cli_json_problems_exit1", okj, (p.returncode, p.stdout))
        p = run(td); check("cli_dir_exit1_on_bad", p.returncode == 1, (p.returncode, p.stdout))
        p = run(); check("cli_no_args_exit2", p.returncode == 2, p.returncode)
        p = run("--bogus"); check("cli_unknown_flag_exit2", p.returncode == 2, p.returncode)
        p = run(os.path.join(td, "missing.md")); check("cli_missing_path_exit2", p.returncode == 2, p.returncode)
        p = run("--help"); check("cli_help_exit0", p.returncode == 0 and "usage" in p.stdout.lower(), (p.returncode, p.stdout))
        p = run(bomfile); check("cli_bom_crlf_file_exit0", p.returncode == 0, (p.returncode, p.stdout, p.stderr))
        # stdin cases
        p = run("-", inp=clean); check("stdin_clean_exit0", p.returncode == 0 and "<stdin>: OK" in p.stdout, (p.returncode, p.stdout, p.stderr))
        p = run("-", inp=dup); check("stdin_dirty_exit1", p.returncode == 1 and "duplicate_key" in p.stdout and "<stdin>" in p.stdout, (p.returncode, p.stdout))
        p = run("-", inp="\ufeff" + clean); check("stdin_bom_clean_exit0", p.returncode == 0, (p.returncode, p.stdout))
        p = run("-", inp=clean.replace("\n", "\r\n")); check("stdin_crlf_clean_exit0", p.returncode == 0, (p.returncode, p.stdout))
        p = run("--json", "-", inp=dup)
        try:
            data = json.loads(p.stdout); oks = p.returncode == 1 and data["checked"] == 1 and data["files"][0]["path"] == "<stdin>" and not data["ok"]
        except Exception:
            oks = False
        check("stdin_json_dirty_exit1", oks, (p.returncode, p.stdout))
        p = run("-", good, inp=clean); check("stdin_plus_file_exit0", p.returncode == 0 and p.stdout.count("OK") == 2, (p.returncode, p.stdout))
    failed = sum(1 for _, ok in CHECKS if not ok)
    print("self_test: %d check(s), %d failed" % (len(CHECKS), failed))
    return 1 if failed else 0
if __name__ == "__main__":
    raise SystemExit(main())
