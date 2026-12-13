#!/usr/bin/env python3
"""Offline self-test for mt_jsonl_lint. Stdlib only, temp fixtures.

v2.2: corrected miscounted max_line_chars expectations.
- types.jsonl line 1 '[1, 2]' is 6 chars: fits at max 10.
- types.jsonl line 2 is 30 chars: only line 2 is line-too-long at max 10.
- good.jsonl lines '{"id": 1}' are 9 chars: fit at max 10 (exit 0).
Rule proved by exact-fit case: 12-char line passes at max 12, fails at 11.

v2.3: removed stray trailing quote at old line 120 (unterminated
string literal in cli_v2_json_combo) and two dead placeholder lines
above the real cli_max_chars_exit1 check. No expectation changed.

v3.0: opt-in duplicate-key detection. All v2.3 checks kept unchanged;
new checks cover default-off, top-level and nested duplicates with
counts preserved, scan_paths forwarding, and CLI text/JSON.
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from mt_jsonl_lint import scan_paths, scan_text  # noqa: E402

FAILURES = []


def check(name, ok, detail=""):
    print(("PASS " if ok else "FAIL ") + name + ((" :: " + str(detail)) if detail and not ok else ""))
    if not ok:
        FAILURES.append(name)


def kinds(result):
    return [(i["line"], i["kind"]) for i in result["issues"]]


def run_cli(args, stdin_text=None):
    return subprocess.run(
        [sys.executable, str(ROOT / "mt_jsonl_lint.py")] + args,
        capture_output=True, text=True, input=stdin_text,
    )


def main():
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        good = td / "good.jsonl"
        good.write_text('{"id": 1}\n{"id": 2}\n\n', encoding="utf-8")
        types = td / "types.jsonl"
        types.write_text('[1, 2]\n{"id": 3, "pad": "xxxxxxxxxx"}\n', encoding="utf-8")
        bad = td / "bad.jsonl"
        bad.write_text('{"id": 1}\nnot json\n[1, 2]\n', encoding="utf-8")
        dup = td / "dup.jsonl"
        dup.write_text('{"id": 1, "id": 2}\n{"id": 3}\n', encoding="utf-8")
        longline = '{"a": 12345}'  # 12 chars
        check("fixture_len_types_line1", len('[1, 2]') == 6)
        check("fixture_len_types_line2", len('{"id": 3, "pad": "xxxxxxxxxx"}') == 30)
        check("fixture_len_good", len('{"id": 1}') == 9)
        check("fixture_len_exact_fit", len(longline) == 12)

        # v1 regression via scan_text
        r = scan_text('{"id": 1}\n', source="x")
        check("valid_ok", r["ok"] and r["records"] == 1 and r["objects"] == 1, r)
        r = scan_text('not json\n', source="x")
        check("invalid_parse", not r["ok"] and kinds(r) == [(1, "parse-error")], r)
        r = scan_text('[1, 2]\n', source="x")
        check("non_object_default", kinds(r) == [(1, "non-object")] and r["records"] == 1 and r["objects"] == 0, r)
        r = scan_text('[1, 2]\n', source="x", require_objects=False)
        check("allow_non_object_api", r["ok"] and r["records"] == 1 and r["objects"] == 0, r)
        r = scan_text('{"id": 1}\n\n', source="x")
        check("blank_allowed_default", r["ok"] and r["blank_lines"] == 1, r)
        r = scan_text('{"id": 1}\n\n', source="x", allow_blank_lines=False)
        check("blank_rejected", kinds(r) == [(2, "blank-line")], r)
        r = scan_text('{"id": 1}\n', source="x", require_keys=("id", "ts"))
        check("require_keys_missing", kinds(r) == [(1, "missing-keys")], r)
        r = scan_text('{"a": 1}\n')
        check("max_chars_short_ok", r["ok"], r)

        # v2 API: exact fit / one over, negative
        r = scan_text(longline + "\n", source="x", max_line_chars=12)
        check("max_chars_exact_fit_ok", r["ok"], r)
        r = scan_text(longline + "\n", source="x", max_line_chars=11)
        check("max_chars_one_over", kinds(r) == [(1, "line-too-long")] and r["records"] == 1, r)
        try:
            scan_text("{}", max_line_chars=-1)
            check("negative_max_api_valueerror", False, "no error")
        except ValueError:
            check("negative_max_api_valueerror", True)
        try:
            scan_paths([str(good)], max_line_chars=-1)
            check("negative_max_paths_valueerror", False, "no error")
        except ValueError:
            check("negative_max_paths_valueerror", True)

        # Corrected v2 scan_paths fixture: only line 2 exceeds 10 chars
        res = scan_paths([types], require_objects=False, max_line_chars=10)
        r = res[0]
        check("scan_paths_v2", r["records"] == 2 and r["objects"] == 1 and kinds(r) == [(2, "line-too-long")], r)

        # v3 API: duplicate keys, default off, counts preserved
        r = scan_text('{"id": 1, "id": 2}\n', source="x")
        check("dup_default_off_ok", r["ok"] and r["records"] == 1 and r["objects"] == 1 and r["reject_duplicate_keys"] is False, r)
        r = scan_text('{"id": 1, "id": 2}\n', source="x", reject_duplicate_keys=True)
        check("dup_top_level", kinds(r) == [(1, "duplicate-key")] and r["records"] == 1 and r["objects"] == 1 and r["reject_duplicate_keys"] is True, r)
        check("dup_top_level_message", r["issues"][0]["message"] == 'duplicate key: "id"', r)
        r = scan_text('{"a": {"x": 1, "x": 2}}\n', source="x", reject_duplicate_keys=True)
        check("dup_nested", kinds(r) == [(1, "duplicate-key")] and r["records"] == 1 and r["objects"] == 1, r)
        r = scan_text('{"id": 1, "id": 2, "id": 3}\n', source="x", reject_duplicate_keys=True)
        check("dup_triple_one_issue", kinds(r) == [(1, "duplicate-key")], r)
        r = scan_text('{"id": 1}\n{"meta": {"x": 1}}\n', source="x", reject_duplicate_keys=True)
        check("dup_clean_ok", r["ok"] and r["objects"] == 2, r)
        r = scan_text('[{"k": 1, "k": 2}]\n', source="x", require_objects=False, reject_duplicate_keys=True)
        check("dup_in_array_object", kinds(r) == [(1, "duplicate-key")] and r["records"] == 1 and r["objects"] == 0, r)
        res = scan_paths([dup])
        check("scan_paths_dup_default_off", res[0]["ok"] and res[0]["records"] == 2 and res[0]["objects"] == 2, res)
        res = scan_paths([dup], reject_duplicate_keys=True)
        check("scan_paths_dup_on", kinds(res[0]) == [(1, "duplicate-key")] and res[0]["records"] == 2 and res[0]["objects"] == 2, res)

        # CLI checks
        p = run_cli([str(good)])
        check("cli_valid_exit0", p.returncode == 0, (p.returncode, p.stdout, p.stderr))
        p = run_cli([str(bad)])
        check("cli_invalid_exit1", p.returncode == 1 and "parse-error" in p.stdout and "non-object" in p.stdout, (p.returncode, p.stdout))
        # Corrected: good.jsonl 9-char lines fit at max 10 -> exit 0
        p = run_cli(["--max-line-chars", "10", str(good)])
        check("cli_max_chars_fits_exit0", p.returncode == 0, (p.returncode, p.stdout, p.stderr))
        p = run_cli(["--max-line-chars", "10", str(types), "--allow-top-level-non-object"])
        check("cli_max_chars_exit1", p.returncode == 1 and "types.jsonl:2: line-too-long" in p.stdout and "types.jsonl:1:" not in p.stdout, (p.returncode, p.stdout))
        p = run_cli(["--max-line-chars", "-1", str(good)])
        check("cli_negative_max_exit2", p.returncode == 2, (p.returncode, p.stdout, p.stderr))
        p = run_cli(["--json", str(good)])
        try:
            payload = json.loads(p.stdout)
            ok = p.returncode == 0 and payload["max_line_chars"] is None and payload["reject_duplicate_keys"] is False and payload["ok"]
        except Exception:
            ok = False; payload = p.stdout
        check("cli_json_max_chars_null_default", ok, payload)
        p = run_cli(["--json", "--max-line-chars", "10", "--allow-top-level-non-object", str(types)])
        try:
            payload = json.loads(p.stdout)
            f = payload["files"][0]
            ok = (p.returncode == 1 and f["records"] == 2 and f["objects"] == 1
                  and [(i["line"], i["kind"]) for i in f["issues"]] == [(2, "line-too-long")]
                  and payload["max_line_chars"] == 10)
        except Exception:
            ok = False; payload = p.stdout
        check("cli_v2_json_combo", ok, payload)
        p = run_cli([str(dup)])
        check("cli_dup_default_off_exit0", p.returncode == 0, (p.returncode, p.stdout, p.stderr))
        p = run_cli(["--reject-duplicate-keys", str(dup)])
        check("cli_dup_rejected_exit1", p.returncode == 1 and "dup.jsonl:1: duplicate-key" in p.stdout and "dup.jsonl:2:" not in p.stdout, (p.returncode, p.stdout))
        p = run_cli(["--json", "--reject-duplicate-keys", str(dup)])
        try:
            payload = json.loads(p.stdout)
            f = payload["files"][0]
            ok = (p.returncode == 1 and payload["reject_duplicate_keys"] is True
                  and f["reject_duplicate_keys"] is True and f["records"] == 2 and f["objects"] == 2
                  and [(i["line"], i["kind"]) for i in f["issues"]] == [(1, "duplicate-key")])
        except Exception:
            ok = False; payload = p.stdout
        check("cli_v3_json_dup_combo", ok, payload)
        p = run_cli(["--reject-duplicate-keys", "-"], stdin_text='{"id": 1, "id": 2}\n')
        check("cli_v3_stdin_dup", p.returncode == 1 and "duplicate-key" in p.stdout, (p.returncode, p.stdout))
        p = run_cli(["-"], stdin_text='{"id": 1}\n')
        check("cli_stdin", p.returncode == 0, (p.returncode, p.stdout))
        p = run_cli(["--allow-top-level-non-object", "-"], stdin_text='[1, 2]\n')
        check("cli_stdin_allow_non_object", p.returncode == 0, (p.returncode, p.stdout))
        p = run_cli(["--max-line-chars", "10", "-"], stdin_text=longline + "\n")
        check("cli_v2_stdin", p.returncode == 1 and "line-too-long" in p.stdout, (p.returncode, p.stdout))
        p = run_cli([str(td / "missing.jsonl")])
        check("cli_missing_file_exit1", p.returncode == 1 and "io-error" in p.stdout, (p.returncode, p.stdout))
        p = run_cli([])
        check("cli_no_args_exit2", p.returncode == 2, (p.returncode, p.stdout, p.stderr))

    print(f"self_test: {len(FAILURES)} failure(s)")
    return 1 if FAILURES else 0


if __name__ == "__main__":
    sys.exit(main())
