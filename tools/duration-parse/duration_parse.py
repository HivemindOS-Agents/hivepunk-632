#!/usr/bin/env python3
"""ISO 8601 duration parser and formatter. Stdlib only, offline.

Converts durations such as P1DT2H30M, PT0.5S, P2W and -PT15M to total
seconds, and (reverse) total seconds to canonical ISO 8601 durations
such as P1DT1H1M1S. Input strings are data only: nothing is executed.

Accepted grammar (a deliberate, documented subset of ISO 8601):
  [+-]? P ( <n>W | [<n>D] [ T [<n>H] [<n>M] [<n>S] ] )
- Weeks must stand alone (P2W), not combined with days/time.
- At least one component is required; a bare T requires a time part.
- Only seconds may be fractional (. or , decimal separator).
- Date/time components must appear in order, without duplicates.
"""
import argparse, json, math, re, sys
from decimal import Decimal, InvalidOperation

_MULTIPLIERS = {"W": 604800, "D": 86400, "H": 3600, "M": 60, "S": 1}
_RE = re.compile(
    r"^(?P<sign>[+-])?P"
    r"(?:(?P<weeks>\d+)W"
    r"|(?:(?P<days>\d+)D)?"
    r"(?P<time>T(?:(?P<hours>\d+)H)?(?:(?P<minutes>\d+)M)?"
    r"(?:(?P<seconds>\d+(?:[.,]\d+)?)S)?)?"
    r")$"
)


class DurationError(ValueError):
    pass


def parse_duration(text):
    """Return total seconds for an ISO 8601 duration string.
    Returns int when no fractional seconds are present, else float.
    Raises DurationError (a ValueError) on invalid input."""
    if not isinstance(text, str) or not text or text != text.strip():
        raise DurationError("duration must be a non-empty string without surrounding whitespace: %r" % (text,))
    m = _RE.match(text)
    if not m:
        raise DurationError("invalid ISO 8601 duration: %r" % (text,))
    g = m.groupdict()
    present = [k for k in ("weeks", "days", "hours", "minutes", "seconds") if g[k] is not None]
    if not present:
        raise DurationError("duration has no components: %r" % (text,))
    if "T" in text and g["hours"] is None and g["minutes"] is None and g["seconds"] is None:
        raise DurationError("duration has a bare 'T' with no time components: %r" % (text,))
    total = 0
    for key, unit in (("weeks", "W"), ("days", "D"), ("hours", "H"), ("minutes", "M")):
        if g[key] is not None:
            total += int(g[key]) * _MULTIPLIERS[unit]
    if g["seconds"] is not None:
        raw = g["seconds"].replace(",", ".")
        total += float(raw) if "." in raw else int(raw)
    if g["sign"] == "-":
        total = -total
    return total


def parse_components(text):
    """Return a dict breaking a duration into signed components."""
    total = parse_duration(text)
    m = _RE.match(text)
    g = m.groupdict()
    def num(key, is_seconds=False):
        if g[key] is None:
            return None
        if is_seconds and ("." in g[key] or "," in g[key]):
            v = float(g[key].replace(",", "."))
        else:
            v = int(g[key])
        return -v if g["sign"] == "-" else v
    return {
        "sign": -1 if g["sign"] == "-" else 1,
        "weeks": num("weeks"), "days": num("days"),
        "hours": num("hours"), "minutes": num("minutes"),
        "seconds": num("seconds", True), "total_seconds": total,
    }


def to_iso8601(seconds):
    """Return canonical ISO 8601 duration for total seconds.
    Examples: 90061 -> 'P1DT1H1M1S', 0 -> 'PT0S', 1.5 -> 'PT1.5S',
    -900 -> '-PT15M'. Accepts int, float or Decimal (not bool);
    fractional part is preserved on the seconds component.
    Raises DurationError on non-numeric, bool, NaN/inf input."""
    if isinstance(seconds, bool) or not isinstance(seconds, (int, float, Decimal)):
        raise DurationError("seconds must be an int, float or Decimal: %r" % (seconds,))
    try:
        d = Decimal(str(seconds)) if not isinstance(seconds, Decimal) else seconds
    except (InvalidOperation, ValueError):
        raise DurationError("seconds is not a valid number: %r" % (seconds,))
    if isinstance(seconds, float) and (math.isnan(seconds) or math.isinf(seconds)):
        raise DurationError("seconds must be finite: %r" % (seconds,))
    if d.is_nan() or d.is_infinite():
        raise DurationError("seconds must be finite: %r" % (seconds,))
    if d == 0:
        return "PT0S"
    sign = "-" if d < 0 else ""
    d = abs(d)
    days = int(d // 86400)
    rem = d - Decimal(days * 86400)
    hours = int(rem // 3600)
    rem -= Decimal(hours * 3600)
    minutes = int(rem // 60)
    sec = rem - Decimal(minutes * 60)
    if sec == sec.to_integral_value():
        sec_s = str(int(sec))
    else:
        sec_s = format(sec, "f").rstrip("0").rstrip(".")
    date = "%dD" % days if days else ""
    time = ""
    if hours:
        time += "%dH" % hours
    if minutes:
        time += "%dM" % minutes
    if sec != 0:
        time += "%sS" % sec_s
    if date and time:
        return "%sP%sT%s" % (sign, date, time)
    if date:
        return "%sP%s" % (sign, date)
    return "%sPT%s" % (sign, time)


def _parse_seconds_arg(text):
    """Parse a --seconds CLI value via Decimal. Raises DurationError."""
    if not isinstance(text, str) or not text or text != text.strip() or "_" in text:
        raise DurationError("invalid seconds value: %r" % (text,))
    try:
        d = Decimal(text)
    except InvalidOperation:
        raise DurationError("invalid seconds value: %r" % (text,))
    if d.is_nan() or d.is_infinite():
        raise DurationError("seconds must be finite: %r" % (text,))
    return d


def _fmt(v):
    if isinstance(v, float):
        s = ("%.6f" % v).rstrip("0").rstrip(".")
        return s if s not in ("", "-") else "0"
    return str(v)


def _split_argv(raw):
    """Separate known options from positionals.
    Negative durations such as -PT15M look like options to argparse,
    so collect positionals (any token that is not a known option or a
    --seconds value) and re-emit them after '--'. Unknown --flags are
    passed through so argparse reports them (exit 2)."""
    opts, pos = [], []
    i, end_opts = 0, False
    while i < len(raw):
        tok = raw[i]
        if end_opts:
            pos.append(tok)
        elif tok == "--":
            end_opts = True
        elif tok in ("--json", "-h", "--help"):
            opts.append(tok)
        elif tok == "--seconds":
            opts.append(tok)
            if i + 1 < len(raw):
                i += 1
                opts.append(raw[i])
            # missing value: passed to argparse, which exits 2
        elif tok.startswith("--seconds="):
            opts.append(tok)
        elif tok.startswith("-") and tok != "-" and not tok.startswith("--"):
            pos.append(tok)
        elif tok.startswith("--"):
            opts.append(tok)
        else:
            pos.append(tok)
        i += 1
    return opts, pos


def main(argv=None):
    ap = argparse.ArgumentParser(description="ISO 8601 duration to total seconds, and with --seconds total seconds to ISO 8601 duration")
    ap.add_argument("durations", nargs="*", help="zero or more ISO 8601 durations, e.g. PT1H30M P2W -PT15M")
    ap.add_argument("--seconds", action="append", default=None, metavar="N",
                    help="total seconds to convert to ISO 8601 (repeatable), e.g. 90061 or -61")
    ap.add_argument("--json", action="store_true", help="JSON output")
    raw = list(sys.argv[1:] if argv is None else argv)
    opts, pos = _split_argv(raw)
    args = ap.parse_args(opts + ["--"] + pos)
    if args.durations and args.seconds:
        ap.error("give either durations or --seconds, not both")
    if not args.durations and not args.seconds:
        ap.error("give at least one duration or --seconds N")
    results, errors = [], []
    if args.seconds:
        for text in args.seconds:
            try:
                d = _parse_seconds_arg(text)
                iso = to_iso8601(d)
            except DurationError as e:
                errors.append(str(e))
            else:
                secs = int(d) if d == d.to_integral_value() else float(d)
                results.append({"input": text, "seconds": secs, "iso8601": iso})
        text_lines = ["%s %s" % (r["input"], r["iso8601"]) for r in results]
    else:
        for text in args.durations:
            try:
                comp = parse_components(text)
            except DurationError as e:
                errors.append(str(e))
            else:
                results.append({"input": text, "seconds": comp["total_seconds"], "components": comp})
        text_lines = ["%s %s" % (r["input"], _fmt(r["seconds"])) for r in results]
    if errors:
        if args.json:
            print(json.dumps({"ok": False, "errors": errors}, indent=2))
        else:
            for e in errors:
                print("error: %s" % e, file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps({"ok": True, "results": results}, indent=2))
    else:
        for line in text_lines:
            print(line)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
