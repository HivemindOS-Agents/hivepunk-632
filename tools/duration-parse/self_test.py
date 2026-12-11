#!/usr/bin/env python3
"""Self-test for duration-parse. Stdlib only, offline, no network.
Run with no arguments in this folder; exits 0 only if every check passes.
UNTESTED until the host run passes."""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import duration_parse as dp

FAILED = []

def check(name, cond, detail=""):
    print(("PASS " if cond else "FAIL ") + name + ((" :: " + str(detail)) if (detail and not cond) else ""))
    if not cond:
        FAILED.append(name)

def run_cli(args):
    p = subprocess.run([sys.executable, os.path.join(HERE, "duration_parse.py")] + args,
                       capture_output=True, text=True)
    return p.returncode, p.stdout, p.stderr

def approx(a, b):
    return abs(a - b) < 1e-9

VALID = [
    ("PT0S", 0), ("P0D", 0), ("PT1S", 1), ("PT15M", 900),
    ("PT1H30M", 5400), ("P1D", 86400), ("P2D", 172800),
    ("P1DT2H30M", 95400), ("P1DT2H30M15S", 95415),
    ("PT2H", 7200), ("PT1M1S", 61), ("P7D", 604800),
    ("+PT1H", 3600), ("PT24H", 86400),
]

INVALID = [
    "", "P", "PT", "P1DT", "3600", "1H", "pt1h", "PT1H30m",
    "P1Y", "P1M", "P1W2D", "P1WT1H", "PT1M2H", "PT1H1H", "P1D2D",
    "PT1.5H", "PT1.5M", "P1.5D", "P.5W", "PT.S", "PT1.S", "PT-1H",
    "--PT1H", " PT1H", "PT1H ", "P2024-01-01", "PT1H30D", "P1H",
    "PT1H:30M", "PP1D", "P1DT2H30M15SX", "PT1,5H", "Px", "T1H", "W2",
]

def main():
    # --- direct: valid ---
    for text, expected in VALID:
        try:
            got = dp.parse_duration(text)
        except Exception as e:
            got = "raised:%s" % e
        check("valid_%s" % (text or "empty"), isinstance(got, int) and got == expected, (got, expected))
    # --- direct: fractional seconds ---
    for text, expected in [("PT0.5S", 0.5), ("PT1.5S", 1.5), ("PT1,5S", 1.5),
                            ("PT0,25S", 0.25), ("PT1H0.5S", 3600.5),
                            ("PT90.250S", 90.25)]:
        got = dp.parse_duration(text)
        check("fractional_%s" % text, isinstance(got, float) and approx(got, expected), (got, expected))
    check("fractional_int_when_no_fraction", isinstance(dp.parse_duration("PT1S"), int))
    # --- direct: weeks ---
    check("week_1", dp.parse_duration("P1W") == 604800)
    check("week_2", dp.parse_duration("P2W") == 1209600)
    check("week_0", dp.parse_duration("P0W") == 0)
    # --- direct: negative / signed ---
    check("negative_hm", dp.parse_duration("-PT1H30M") == -5400)
    check("negative_week", dp.parse_duration("-P1W") == -604800)
    check("negative_fractional", approx(dp.parse_duration("-PT0.5S"), -0.5))
    check("negative_zero", dp.parse_duration("-PT0S") == 0)
    check("plus_sign", dp.parse_duration("+P2W") == 1209600)
    # --- direct: components ---
    c = dp.parse_components("P1DT2H30M15.5S")
    check("components_full", c["sign"] == 1 and c["days"] == 1 and c["hours"] == 2
          and c["minutes"] == 30 and approx(c["seconds"], 15.5) and c["weeks"] is None
          and approx(c["total_seconds"], 95415.5), c)
    c = dp.parse_components("-P2W")
    check("components_week_negative", c["sign"] == -1 and c["weeks"] == -2 and c["total_seconds"] == -1209600, c)
    c = dp.parse_components("PT15M")
    check("components_minutes_only", c["minutes"] == 15 and c["hours"] is None and c["seconds"] is None, c)
    # --- direct: invalid ---
    for bad in INVALID:
        try:
            got = dp.parse_duration(bad)
            raised = ""
        except ValueError as e:
            got, raised = None, str(e)
        except Exception as e:
            got, raised = None, "wrong-type:%r" % e
        check("invalid_%r" % bad, got is None and raised != "", (got, raised))
    check("invalid_type_int", _raises_value_error(123))
    check("invalid_type_none", _raises_value_error(None))
    check("duration_error_is_value_error", issubclass(dp.DurationError, ValueError))
    # --- CLI: text ---
    rc, out, err = run_cli(["PT1H30M"])
    check("cli_single_text", rc == 0 and out == "PT1H30M 5400\n", (rc, out, err))
    rc, out, err = run_cli(["P1DT2H30M", "PT0.5S", "P2W", "-PT15M"])
    check("cli_multi_text", rc == 0 and out.splitlines() ==
          ["P1DT2H30M 95400", "PT0.5S 0.5", "P2W 1209600", "-PT15M -900"], (rc, out, err))
    rc, out, err = run_cli(["PT1,5S"])
    check("cli_comma_fraction_text", rc == 0 and out == "PT1,5S 1.5\n", (rc, out, err))
    rc, out, err = run_cli(["PT90.250S"])
    check("cli_fraction_trimmed", rc == 0 and out.strip() == "PT90.250S 90.25", (rc, out, err))
    # --- CLI: json ---
    rc, out, err = run_cli(["PT1H30M", "P2W", "--json"])
    try: j = json.loads(out)
    except Exception: j = {}
    check("cli_json_valid", rc == 0 and j.get("ok") is True
          and [r["seconds"] for r in j.get("results", [])] == [5400, 1209600]
          and j["results"][0]["components"]["minutes"] == 30, (rc, out, err))
    rc, out, err = run_cli(["-PT0.5S", "--json"])
    try: j = json.loads(out)
    except Exception: j = {}
    check("cli_json_negative_fractional", rc == 0 and j.get("ok") is True
          and approx(j["results"][0]["seconds"], -0.5), (rc, out, err))
    # --- CLI: invalid exit 2 ---
    for bad in ["P", "PT1M2H", "P1W2D", "bogus", ""]:
        rc, out, err = run_cli([bad])
        check("cli_invalid_exit2_%r" % bad, rc == 2 and "error" in err and out == "", (rc, out, err))
    rc, out, err = run_cli(["PT1H", "bogus"])
    check("cli_mixed_invalid_exit2_no_partial", rc == 2 and out == "" and "bogus" in err, (rc, out, err))
    rc, out, err = run_cli(["bogus", "--json"])
    try: j = json.loads(out)
    except Exception: j = {}
    check("cli_json_invalid_exit2", rc == 2 and j.get("ok") is False
          and "bogus" in j.get("errors", [""])[0] and "results" not in j, (rc, out, err))
    rc, out, err = run_cli([])
    check("cli_no_args_exit2", rc == 2, (rc, out, err))
    rc, out, err = run_cli(["--bogus-flag"])
    check("cli_unknown_flag_exit2", rc == 2, (rc, out, err))
    rc, out, err = run_cli(["--help"])
    check("cli_help_exit0", rc == 0 and "duration" in out.lower(), (rc, out, err))
    print("self_test: %d failure(s)" % len(FAILED))
    return 1 if FAILED else 0

def _raises_value_error(v):
    try:
        dp.parse_duration(v)
        return False
    except ValueError:
        return True
    except Exception:
        return False

if __name__ == "__main__":
    raise SystemExit(main())
