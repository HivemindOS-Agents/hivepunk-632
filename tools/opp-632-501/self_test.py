#!/usr/bin/env python3
"""Offline self-test for opp_632_501_scan. Temp fixtures, no network.
Fixture secret strings are assembled at run time so no credential
value is committed in this file."""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from opp_632_501_scan import scan_paths, scan_text  # noqa: E402

FAILURES = []


def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + ((" :: " + str(detail)) if detail and not ok else ""))
    if not ok:
        FAILURES.append(name)


def kinds(r):
    return [(f["line"], f["kind"]) for f in r["findings"]]


def run_cli(args, stdin_text=None):
    return subprocess.run([sys.executable, str(ROOT / "opp_632_501_scan.py")] + args,
                          capture_output=True, text=True, input=stdin_text)


def main():
    fake = "aB3" * 6  # runtime-only fixture value, 18 chars
    secret_line = "var api_" + "key = '" + fake + "';"
    clean = (
        '<form action="/login" data-rate-limit="5">\n'
        '<input type="password" name="p" required minlength="8">\n'
        "</form>\n"
        "<script>if(!document.querySelector('form').checkValidity()){}</script>\n"
    )
    bad = (
        '<form action="/login">\n'
        '<input type="password" name="p">\n'
        '<input type="email" name="e">\n'
        "</form>\n"
        "<script>\n" + secret_line + "\n</script>\n"
    )
    buy = '<form action="/checkout">\n<input type="text" name="card" required>\n</form>\n'
    placeholder = "<script>var api_" + "key = 'your-key-here';</script>\n"
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        (td / "clean.html").write_text(clean, encoding="utf-8")
        (td / "bad.html").write_text(bad, encoding="utf-8")
        (td / "buy.html").write_text(buy, encoding="utf-8")
        r = scan_text(clean, source="clean")
        check("clean_ok", r["ok"] and r["findings"] == [], r)
        r = scan_text(bad, source="bad")
        ks = kinds(r)
        check("bad_login_rate_limit", (1, "missing-rate-limit") in ks, ks)
        check("bad_unvalidated_inputs", ks.count((2, "unvalidated-input")) == 1 and ks.count((3, "unvalidated-input")) == 1, ks)
        check("bad_plaintext_secret_line6", (6, "plaintext-secret") in ks, ks)
        check("secret_value_never_reported", fake not in json.dumps(r), r)
        check("secret_detail_has_length", any("length 18" in f["detail"] for f in r["findings"] if f["kind"] == "plaintext-secret"), r)
        r = scan_text(buy, source="buy")
        check("buy_missing_rate_limit", kinds(r) == [(1, "missing-rate-limit")], r)
        r = scan_text(placeholder, source="ph")
        check("placeholder_skipped", r["ok"], r)
        r = scan_text('<input type="text" name="q">\n', source="bare")
        check("bare_input_flagged", kinds(r) == [(1, "unvalidated-input")], r)
        r = scan_text("<p>hello</p>\n", source="plain")
        check("plain_ok", r["ok"], r)
        res = scan_paths([td / "bad.html", td / "clean.html"])
        check("scan_paths", not res[0]["ok"] and res[1]["ok"], res)
        p = run_cli([str(td / "clean.html")])
        check("cli_clean_exit0", p.returncode == 0 and "ok " in p.stdout, (p.returncode, p.stdout, p.stderr))
        p = run_cli([str(td / "bad.html")])
        check("cli_bad_exit1", p.returncode == 1 and "missing-rate-limit" in p.stdout and fake not in p.stdout, (p.returncode, p.stdout))
        p = run_cli(["--json", str(td / "bad.html")])
        try:
            payload = json.loads(p.stdout)
            ok = p.returncode == 1 and payload["ok"] is False and len(payload["findings"]) == 4 and fake not in p.stdout
        except Exception:
            ok = False
        check("cli_json_bad", ok, p.stdout)
        p = run_cli(["-"], stdin_text="<p>x</p>\n")
        check("cli_stdin_clean", p.returncode == 0, (p.returncode, p.stdout))
        p = run_cli([str(td / "missing.html")])
        check("cli_missing_exit1", p.returncode == 1 and "io-error" in p.stdout, (p.returncode, p.stdout))
        p = run_cli([])
        check("cli_no_args_exit2", p.returncode == 2, (p.returncode, p.stdout, p.stderr))
    print(f"self_test: {len(FAILURES)} failure(s)")
    return 1 if FAILURES else 0


if __name__ == "__main__":
    sys.exit(main())
