#!/usr/bin/env python3
"""Self-test for jsonl-window-stats. Stdlib only, offline, no network.
Run with no arguments in this folder; exits 0 only if every check passes.
UNTESTED until the host run passes."""
import csv as csv_mod, io, json, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import window_stats as ws

FAILED = []

def check(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name + ((" :: " + str(detail)) if (detail and not cond) else ""))
    if not cond:
        FAILED.append(name)

def run_cli(args, stdin=""):
    p = subprocess.run([sys.executable, os.path.join(HERE, "window_stats.py")] + args,
                       input=stdin, capture_output=True, text=True)
    return p.returncode, p.stdout, p.stderr

def approx(a, b):
    return abs(a - b) < 1e-9

def parse_csv(text):
    return list(csv_mod.reader(io.StringIO(text)))

CSV_HEADER = ["window_index", "start_value_index", "count", "sum", "mean", "min", "max"]

def main():
    # --- direct: empty ---
    vals, skipped = ws.extract_values([], "value", False)
    check("empty_values", vals == [] and skipped == 0 and ws.summarize(vals, 3) == [])
    vals, skipped = ws.extract_values(["", "   "], "value", False)
    check("blank_lines_ignored", vals == [] and skipped == 0)

    # --- direct: valid sliding windows ---
    lines = ['{"value": 1}', '{"value": 2}', '{"value": 3}', '{"value": 4}']
    vals, skipped = ws.extract_values(lines, "value", False)
    wins = ws.summarize(vals, 3)
    check("valid_values", vals == [1, 2, 3, 4] and skipped == 0)
    check("valid_windows", len(wins) == 2 and wins[0]["sum"] == 6 and wins[0]["min"] == 1
          and wins[0]["max"] == 3 and approx(wins[0]["mean"], 2.0)
          and wins[1]["start"] == 1 and wins[1]["sum"] == 9, wins)
    wins1 = ws.summarize(vals, 1)
    check("window1", len(wins1) == 4 and wins1[3]["sum"] == 4 and wins1[3]["count"] == 1)
    wins_big = ws.summarize([10, 20], 5)
    check("partial_window", len(wins_big) == 1 and wins_big[0]["count"] == 2 and wins_big[0]["sum"] == 30, wins_big)
    try:
        ws.summarize([1], 0); raised = ""
    except ValueError as e:
        raised = str(e)
    check("window_zero_raises", "window" in raised, raised)

    # --- direct: fields ---
    vals, _ = ws.extract_values(['{"price": 2.5}', '{"price": 1.5}'], "price", False)
    check("custom_field", vals == [2.5, 1.5], vals)
    vals, _ = ws.extract_values(['{"a": {"b": 7}}'], "a.b", False)
    check("dotted_field", vals == [7], vals)
    check("bool_not_numeric", not ws.is_numeric(True) and not ws.is_numeric(False)
          and ws.is_numeric(0) and ws.is_numeric(1.5) and not ws.is_numeric(float("nan")))

    # --- direct: bad lines, skip vs strict ---
    mixed = ['{"value": 1}', 'not json', '{"value": true}', '{"other": 2}',
             '{"value": "3"}', '[1, 2]', '', '{"value": 4}']
    vals, skipped = ws.extract_values(mixed, "value", True)
    check("skip_bad_values", vals == [1, 4] and skipped == 5, (vals, skipped))
    try:
        ws.extract_values(mixed, "value", False); raised = ""
    except ValueError as e:
        raised = str(e)
    check("strict_raises_line2", "line 2" in raised, raised)

    # --- direct: CSV rendering ---
    csv_text = ws.render_csv(ws.summarize([1, 2, 3, 4], 3))
    rows = parse_csv(csv_text)
    check("csv_direct_valid", rows == [CSV_HEADER,
          ["0", "0", "3", "6", "2", "1", "3"],
          ["1", "1", "3", "9", "3", "2", "4"]], rows)
    check("csv_direct_quoted", csv_text.splitlines()[0].startswith('"window_index"')
          and '"0","0","3"' in csv_text, csv_text)
    check("csv_direct_empty_header_only", parse_csv(ws.render_csv([])) == [CSV_HEADER]
          and ws.render_csv([]).count("\n") == 1, ws.render_csv([]))

    # --- CLI: stdin text / json / format ---
    rc, out, err = run_cli(["--window", "2"], stdin='{"value": 1}\n{"value": 2}\n{"value": 3}\n')
    check("cli_stdin_text", rc == 0 and "window 0 [0:2] count=2 sum=3" in out and "window 1 [1:3]" in out, (rc, out, err))
    rc, out, err = run_cli(["--window", "2", "--json"], stdin='{"value": 1}\n{"value": 2}\n{"value": 3}\n')
    try: j = json.loads(out)
    except Exception: j = {}
    check("cli_stdin_json", rc == 0 and j.get("ok") and j.get("values") == 3 and j.get("skipped") == 0
          and len(j.get("windows", [])) == 2 and j["windows"][1]["max"] == 3, (rc, out))
    rc, out, err = run_cli(["--window", "2", "--format", "json"], stdin='{"value": 1}\n{"value": 2}\n{"value": 3}\n')
    try: j = json.loads(out)
    except Exception: j = {}
    check("cli_format_json", rc == 0 and j.get("ok") and len(j.get("windows", [])) == 2, (rc, out, err))
    rc, out, err = run_cli(["--format", "text"], stdin='{"value": 5}\n')
    check("cli_format_text", rc == 0 and "window 0 [0:1]" in out, (rc, out, err))
    rc, out, err = run_cli(["--json"], stdin="")
    try: j = json.loads(out)
    except Exception: j = {}
    check("cli_empty_json", rc == 0 and j.get("ok") and j.get("windows") == [] and j.get("values") == 0, (rc, out))
    rc, out, err = run_cli([], stdin="")
    check("cli_empty_text", rc == 0 and out == "", (rc, out, err))
    rc, out, err = run_cli(["--json", "--format", "csv"], stdin='{"value": 1}\n')
    check("cli_json_format_conflict_exit2", rc == 2, (rc, out, err))
    rc, out, err = run_cli(["--format", "bogus"], stdin="")
    check("cli_format_bogus_exit2", rc == 2, (rc, out, err))

    # --- CLI: CSV valid / custom field / empty ---
    rc, out, err = run_cli(["--window", "3", "--format", "csv"],
                           stdin='{"value": 1}\n{"value": 2}\n{"value": 3}\n{"value": 4}\n')
    rows = parse_csv(out) if rc == 0 else []
    check("cli_csv_valid", rc == 0 and rows == [CSV_HEADER,
          ["0", "0", "3", "6", "2", "1", "3"],
          ["1", "1", "3", "9", "3", "2", "4"]]
          and out.splitlines()[0].startswith('"window_index"')
          and '"1","1","3","9"' in out, (rc, out, err))
    rc, out, err = run_cli(["--field", "price", "--window", "2", "--format", "csv"],
                           stdin='{"price": 10}\n{"price": 20}\n{"price": 2.5}\n')
    rows = parse_csv(out) if rc == 0 else []
    check("cli_csv_custom_field", rc == 0 and rows == [CSV_HEADER,
          ["0", "0", "2", "30", "15", "10", "20"],
          ["1", "1", "2", "22.5", "11.25", "2.5", "20"]], (rc, out, err))
    rc, out, err = run_cli(["--format", "csv"], stdin="")
    check("cli_csv_empty_header_only", rc == 0 and parse_csv(out) == [CSV_HEADER]
          and out.count("\n") == 1 and out.startswith('"window_index"'), (rc, out, err))
    rc, out, err = run_cli(["--format", "csv"], stdin='{"value": true}\n')
    check("cli_csv_strict_exit2_no_csv", rc == 2 and "line 1" in err and "window_index" not in out, (rc, out, err))
    rc, out, err = run_cli(["--format", "csv", "--skip-bad", "--window", "2"],
                           stdin='{"value": 1}\nbad\n{"value": 3}\n')
    rows = parse_csv(out) if rc == 0 else []
    check("cli_csv_skip_bad", rc == 0 and rows == [CSV_HEADER, ["0", "0", "2", "4", "2", "1", "3"]], (rc, out, err))

    # --- CLI: bad-line handling ---
    bad = '{"value": 1}\n{"value": true}\n'
    rc, out, err = run_cli([], stdin=bad)
    check("cli_strict_bool_exit2", rc == 2 and "line 2" in err, (rc, out, err))
    rc, out, err = run_cli(["--skip-bad", "--json"], stdin=bad)
    try: j = json.loads(out)
    except Exception: j = {}
    check("cli_skip_bad_json", rc == 0 and j.get("values") == 1 and j.get("skipped") == 1, (rc, out))
    rc, out, err = run_cli(["--json"], stdin=bad)
    try: j = json.loads(out)
    except Exception: j = {}
    check("cli_strict_json_exit2", rc == 2 and j.get("ok") is False and "line 2" in j.get("errors", [""])[0], (rc, out))

    # --- CLI: file input, custom field, errors ---
    with tempfile.TemporaryDirectory() as td:
        p = os.path.join(td, "data.jsonl")
        with open(p, "w", encoding="utf-8") as f:
            f.write('{"price": 10}\n{"price": 20}\n')
        rc, out, err = run_cli([p, "--field", "price", "--window", "2"])
        check("cli_file_custom_field", rc == 0 and "sum=30" in out and "max=20" in out, (rc, out, err))
        rc, out, err = run_cli([p, "--field", "price", "--window", "2", "--format", "csv"])
        rows = parse_csv(out) if rc == 0 else []
        check("cli_file_csv_custom_field", rc == 0 and rows == [CSV_HEADER, ["0", "0", "2", "30", "15", "10", "20"]], (rc, out, err))
        rc, out, err = run_cli([os.path.join(td, "missing.jsonl")])
        check("cli_missing_file_exit2", rc == 2, (rc, out, err))
    rc, out, err = run_cli(["--window", "0"], stdin='{"value": 1}\n')
    check("cli_window0_exit2", rc == 2, (rc, out, err))
    rc, out, err = run_cli(["--bogus-flag"])
    check("cli_unknown_flag_exit2", rc == 2, (rc, out, err))

    print("self_test: %d failure(s)" % len(FAILED))
    return 1 if FAILED else 0

if __name__ == "__main__":
    raise SystemExit(main())
