#!/usr/bin/env python3
"""Offline self-test for mt_jsonl_lint (v1 regression + v2 flags).
Stdlib only; creates temp fixtures."""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from mt_jsonl_lint import format_results, scan_paths, scan_text  # noqa: E402

FAILURES = []


def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + ((" :: " + detail) if (detail and not ok) else ""))
    if not ok:
        FAILURES.append(name)


def kinds(result):
    return [(i["line"], i["kind"]) for i in result["issues"]]


def run_cli(*args, input_text=None):
    return subprocess.run(
        [sys.executable, str(ROOT / "mt_jsonl_lint.py"), *args],
        capture_output=True, text=True, input=input_text, cwd=str(ROOT),
        timeout=60,
    )


def main():
    # --- v1 regression: valid input --------------------------------------
    r = scan_text('{"a": 1}\n{"a": 2, "b": [true, null]}\n', source="ok.jsonl")
    check("valid_ok", r["ok"] and r["lines"] == 2 and r["records"] == 2 and r["objects"] == 2, repr(r))
    check("valid_no_issues", r["issues"] == [] and "ok ok.jsonl" in format_results([r]))
    check("v2_defaults", r.get("max_line_chars") is None, repr(r))

    # --- v1 regression: empty input ----------------------------------------
    r = scan_text("", source="empty.jsonl")
    check("empty_ok", r["ok"] and r["lines"] == 0 and r["records"] == 0, repr(r))

    # --- v1 regression: parse errors report file:line ----------------------
    r = scan_text('{"a": 1}\nnot json\n{"a": }\n{"a": 3}\n', source="bad.jsonl")
    check("parse_errors", kinds(r) == [(2, "parse-error"), (3, "parse-error")], repr(kinds(r)))
    check("parse_error_location", "bad.jsonl:2: parse-error:" in format_results([r]))
    check("parse_counts", not r["ok"] and r["records"] == 2 and r["objects"] == 2, repr(r))

    # --- v1 regression: non-objects rejected by default --------------------
    r = scan_text('[1, 2]\n"hi"\n42\ntrue\nnull\n{"a": 1}\n', source="types.jsonl")
    check("non_objects", kinds(r) == [(n, "non-object") for n in (1, 2, 3, 4, 5)], repr(kinds(r)))
    check("non_object_counts", r["records"] == 6 and r["objects"] == 1, repr(r))
    r2 = scan_text('[1, 2]\n42\n', source="any.jsonl", require_objects=False)
    check("non_object_allowed_api", r2["ok"] and r2["records"] == 2 and r2["objects"] == 0, repr(r2))

    # --- v1 regression: blank lines -----------------------------------------
    text = '{"a": 1}\n\n   \n{"a": 2}\n'
    r = scan_text(text, source="blank.jsonl")
    check("blank_allowed_counted", r["ok"] and r["blank_lines"] == 2 and r["records"] == 2, repr(r))
    r = scan_text(text, source="blank.jsonl", allow_blank_lines=False)
    check("blank_rejected", kinds(r) == [(2, "blank-line"), (3, "blank-line")], repr(kinds(r)))
    r = scan_text('{"a": 1}\n', source="trail.jsonl", allow_blank_lines=False)
    check("trailing_newline_not_blank", r["ok"] and r["blank_lines"] == 0, repr(r))

    # --- v1 regression: required keys ----------------------------------------
    r = scan_text('{"id": 1, "ts": 0}\n{"id": 2}\n{"ts": 3}\n{"id": null, "ts": null}\n',
                  source="keys.jsonl", require_keys=("id", "ts"))
    check("require_keys", kinds(r) == [(2, "missing-keys"), (3, "missing-keys")], repr(kinds(r)))
    check("require_keys_message", "missing required keys: ts" in r["issues"][0]["message"], repr(r["issues"]))
    check("require_keys_null_counts_present", r["records"] == 4 and r["objects"] == 4, repr(r))
    r = scan_text('[1]\n', source="keys2.jsonl", require_keys=("id",))
    check("require_keys_skip_non_object", kinds(r) == [(1, "non-object")], repr(kinds(r)))

    # --- v2: --max-line-chars via API -----------------------------------------
    long_line = '{"a": "' + "x" * 20 + '"}'   # 29 chars
    text = '{"a": 1}\n' + long_line + '\n{"a": 2}\n'
    r = scan_text(text, source="long.jsonl")
    check("max_chars_default_unlimited", r["ok"] and r["records"] == 3, repr(r))
    r = scan_text(text, source="long.jsonl", max_line_chars=10)
    check("max_chars_flags_line", kinds(r) == [(2, "line-too-long")], repr(kinds(r)))
    check("max_chars_location", "long.jsonl:2: line-too-long:" in format_results([r]))
    check("max_chars_message", "exceeds max 10" in r["issues"][0]["message"], repr(r["issues"]))
    check("max_chars_still_parsed", r["records"] == 3 and r["objects"] == 3, repr(r))
    exact = '{"a": 12345}'  # 12 chars
    check("max_chars_exact_fit_ok", scan_text(exact + "\n", source="e.jsonl", max_line_chars=len(exact))["ok"])
    r = scan_text(exact + "\n", source="e.jsonl", max_line_chars=len(exact) - 1)
    check("max_chars_one_over", kinds(r) == [(1, "line-too-long")], repr(kinds(r)))
    check("max_chars_zero_flags_nonblank", kinds(scan_text('{"a": 1}\n', source="z.jsonl", max_line_chars=0)) == [(1, "line-too-long")])
    check("max_chars_zero_empty_ok", scan_text("", source="z.jsonl", max_line_chars=0)["ok"])
    # an over-long unparseable line yields both issues, length first
    r = scan_text("not json at all\n", source="both.jsonl", max_line_chars=3)
    check("max_chars_plus_parse", kinds(r) == [(1, "line-too-long"), (1, "parse-error")], repr(kinds(r)))
    # length flag combines with non-object default and blank rules, no masking
    r = scan_text('[1, 2, 3, 4]\n\n', source="combo.jsonl", max_line_chars=3, allow_blank_lines=False)
    check("max_chars_combo", kinds(r) == [(1, "line-too-long"), (1, "non-object"), (2, "blank-line")], repr(kinds(r)))

    # --- v2: allow-top-level-non-object via API equivalence -------------------
    r = scan_text('[1]\n"s"\n{"a": 1}\n', source="any2.jsonl", require_objects=False)
    check("allow_non_object_mixed", r["ok"] and r["records"] == 3 and r["objects"] == 1, repr(r))

    # --- scan_paths over temp fixtures (v1 + v2) ------------------------------
    with tempfile.TemporaryDirectory() as tmp:
        good = Path(tmp) / "good.jsonl"
        bad = Path(tmp) / "bad.jsonl"
        types = Path(tmp) / "types.jsonl"
        missing = Path(tmp) / "missing.jsonl"
        good.write_text('{"id": 1}\n\n{"id": 2}\n', encoding="utf-8")
        bad.write_text('{"id": 1}\noops\n', encoding="utf-8")
        types.write_text('[1, 2]\n{"id": 3, "pad": "xxxxxxxxxx"}\n', encoding="utf-8")
        results = scan_paths([good, bad, missing], require_keys=("id",))
        check("scan_paths_sources", [x["source"] for x in results] == [str(good), str(bad), str(missing)], repr(results))
        check("scan_paths_good", results[0]["ok"] and results[0]["blank_lines"] == 1, repr(results[0]))
        check("scan_paths_bad", kinds(results[1]) == [(2, "parse-error")], repr(results[1]))
        check("scan_paths_missing_file", kinds(results[2]) == [(0, "io-error")] and not results[2]["ok"], repr(results[2]))
        # v2 flags through scan_paths: line 2 of types.jsonl is 26 chars
        r = scan_paths([types], max_line_chars=10, require_objects=False)[0]
        check("scan_paths_v2", kinds(r) == [(1, "line-too-long"), (2, "line-too-long")] and r["records"] == 2, repr(r))
        r = scan_paths([types])[0]
        check("scan_paths_v2_defaults", kinds(r) == [(1, "non-object")], repr(kinds(r)))

        # --- CLI: v1 regression ------------------------------------------------
        p = run_cli(str(good))
        check("cli_valid_exit0", p.returncode == 0 and "ok " in p.stdout, "rc=%s out=%r err=%r" % (p.returncode, p.stdout, p.stderr))
        p = run_cli(str(bad))
        check("cli_invalid_exit1", p.returncode == 1 and ("%s:2: parse-error:" % bad) in p.stdout, "rc=%s out=%r" % (p.returncode, p.stdout))
        p = run_cli("--require-keys", "id,ts", str(good))
        check("cli_require_keys", p.returncode == 1 and "missing-keys" in p.stdout and "ts" in p.stdout, "rc=%s out=%r" % (p.returncode, p.stdout))
        p = run_cli("--require-keys", "id", "--require-keys", "ts", str(good))
        check("cli_require_keys_repeated", p.returncode == 1 and "missing required keys: ts" in p.stdout, "rc=%s out=%r" % (p.returncode, p.stdout))
        p = run_cli("--no-allow-blank-lines", str(good))
        check("cli_no_blank", p.returncode == 1 and "blank-line" in p.stdout, "rc=%s out=%r" % (p.returncode, p.stdout))
        p = run_cli("--allow-blank-lines", str(good))
        check("cli_allow_blank", p.returncode == 0, "rc=%s out=%r" % (p.returncode, p.stdout))
        p = run_cli("--allow-non-object", str(types))
        check("cli_allow_non_object_v1_name", p.returncode == 0, "rc=%s out=%r" % (p.returncode, p.stdout))
        p = run_cli("--json", "--require-keys", "id", str(bad))
        try:
            payload = json.loads(p.stdout)
            json_ok = (payload["ok"] is False and payload["require_keys"] == ["id"]
                       and payload["issues"][0]["kind"] == "parse-error"
                       and payload["issues"][0]["line"] == 2
                       and payload["files"][0]["source"] == str(bad))
        except Exception as exc:  # noqa: BLE001 - report as failure detail
            json_ok, payload = False, repr(exc)
        check("cli_json", p.returncode == 1 and json_ok, "rc=%s out=%r" % (p.returncode, payload))
        p = run_cli("--json", str(good))
        check("cli_json_clean_exit0", p.returncode == 0 and json.loads(p.stdout)["ok"] is True, "rc=%s out=%r" % (p.returncode, p.stdout))

        # --- CLI: v2 flags ------------------------------------------------------
        p = run_cli(str(types))
        check("cli_non_object_default_exit1", p.returncode == 1 and "non-object" in p.stdout, "rc=%s out=%r" % (p.returncode, p.stdout))
        p = run_cli("--allow-top-level-non-object", str(types))
        check("cli_allow_top_level_non_object", p.returncode == 0 and "non-object" not in p.stdout, "rc=%s out=%r" % (p.returncode, p.stdout))
        p = run_cli("--max-line-chars", "10", str(good))
        check("cli_max_chars_exit1", p.returncode == 1 and ("%s:1: line-too-long:" % good) in p.stdout and "exceeds max 10" in p.stdout, "rc=%s out=%r" % (p.returncode, p.stdout))
        p = run_cli("--max-line-chars", "1000", str(good))
        check("cli_max_chars_high_exit0", p.returncode == 0, "rc=%s out=%r" % (p.returncode, p.stdout))
        p = run_cli("--max-line-chars=8", str(good))
        check("cli_max_chars_equals_form", p.returncode == 1 and "line-too-long" in p.stdout, "rc=%s out=%r" % (p.returncode, p.stdout))
        p = run_cli("--max-line-chars", "-1", str(good))
        check("cli_max_chars_negative_exit2", p.returncode == 2, "rc=%s out=%r err=%r" % (p.returncode, p.stdout, p.stderr))
        p = run_cli("--max-line-chars", "notanint", str(good))
        check("cli_max_chars_bad_value_exit2", p.returncode == 2, "rc=%s out=%r" % (p.returncode, p.stdout))
        p = run_cli("--allow-top-level-non-object", "--max-line-chars", "10", "--json", str(types))
        try:
            payload = json.loads(p.stdout)
            combo_ok = (payload["max_line_chars"] == 10
                        and [i["kind"] for i in payload["issues"]] == ["line-too-long", "line-too-long"])
        except Exception as exc:  # noqa: BLE001
            combo_ok, payload = False, repr(exc)
        check("cli_v2_json_combo", p.returncode == 1 and combo_ok, "rc=%s out=%r" % (p.returncode, payload))
        p = run_cli("--json", str(good))
        check("cli_json_max_chars_null_default", json.loads(p.stdout)["max_line_chars"] is None)
        p = run_cli("--max-line-chars", "3", "-", input_text='{"a": 1}\n[2]\n')
        check("cli_v2_stdin", p.returncode == 1 and "<stdin>:1: line-too-long:" in p.stdout and "<stdin>:2: non-object:" in p.stdout, "rc=%s out=%r" % (p.returncode, p.stdout))

        # --- CLI: stdin / missing / usage (v1 regression) ------------------------
        p = run_cli("-", input_text='{"a": 1}\n[2]\n')
        check("cli_stdin", p.returncode == 1 and "<stdin>:2: non-object:" in p.stdout, "rc=%s out=%r" % (p.returncode, p.stdout))
        p = run_cli("--allow-top-level-non-object", "-", input_text='{"a": 1}\n[2]\n')
        check("cli_stdin_allow_non_object", p.returncode == 0, "rc=%s out=%r" % (p.returncode, p.stdout))
        p = run_cli(str(missing))
        check("cli_missing_file_exit1", p.returncode == 1 and "io-error" in p.stdout, "rc=%s out=%r" % (p.returncode, p.stdout))
        p = run_cli()
        check("cli_no_args_exit2", p.returncode == 2, "rc=%s out=%r" % (p.returncode, p.stdout))

    print("self_test: %d failure(s)" % len(FAILURES))
    return 1 if FAILURES else 0


if __name__ == "__main__":
    sys.exit(main())
