#!/usr/bin/env python3
"""JSONL sliding-window summariser. Stdlib only, offline.

Reads JSON Lines in order, extracts a numeric field (default 'value',
booleans and non-finite numbers are not numeric), and emits per-window
count/sum/mean/min/max for sliding windows (default step 1, overridable
with --step). Input file content is data only: nothing in it is executed
or followed as instructions.
"""
import argparse, csv, io, json, math, sys

CSV_COLUMNS = ["window_index", "start_value_index", "count", "sum", "mean", "min", "max"]


def _lookup(obj, field):
    cur = obj
    for part in field.split("."):
        if not isinstance(cur, dict) or part not in cur:
            return None, False
        cur = cur[part]
    return cur, True


def is_numeric(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(float(v))


def extract_values(lines, field="value", skip_bad=False):
    """Return (values, skipped). Raise ValueError on first bad line if not skip_bad.
    Blank lines are ignored and not counted as skipped."""
    values, skipped = [], 0
    for lineno, raw in enumerate(lines, 1):
        if not raw.strip():
            continue
        bad = None
        try:
            obj = json.loads(raw)
        except Exception as e:
            bad = "line %d: invalid JSON (%s)" % (lineno, e)
        else:
            if not isinstance(obj, dict):
                bad = "line %d: not a JSON object" % lineno
            else:
                val, found = _lookup(obj, field)
                if not found:
                    bad = "line %d: missing field %r" % (lineno, field)
                elif not is_numeric(val):
                    bad = "line %d: field %r is not numeric (%r)" % (lineno, field, val)
                else:
                    values.append(val)
        if bad is not None:
            if skip_bad:
                skipped += 1
            else:
                raise ValueError(bad)
    return values, skipped


def summarize(values, window=3, step=1):
    """Sliding windows of `window` values, advancing `step` values per window.
    Only full windows, except a single partial window when
    0 < len(values) < window. step must be >= 1."""
    if window < 1:
        raise ValueError("window must be >= 1")
    if step < 1:
        raise ValueError("step must be >= 1")
    out = []
    if not values:
        return out
    starts = range(0, len(values) - window + 1, step) if len(values) >= window else [0]
    for i, s in enumerate(starts):
        chunk = values[s:s + window]
        total = sum(chunk)
        out.append({
            "index": i, "start": s, "end": s + len(chunk),
            "count": len(chunk), "sum": total,
            "mean": total / len(chunk), "min": min(chunk), "max": max(chunk),
        })
    return out


def _fmt(v):
    if isinstance(v, float):
        return ("%.6f" % v).rstrip("0").rstrip(".") if "." in ("%.6f" % v) else str(v)
    return str(v)


def render_csv(windows):
    """CSV text: header plus one fully-quoted row per window.
    Columns: window_index,start_value_index,count,sum,mean,min,max
    Empty windows -> header only (with trailing newline)."""
    buf = io.StringIO()
    writer = csv.writer(buf, quoting=csv.QUOTE_ALL, lineterminator="\n")
    writer.writerow(CSV_COLUMNS)
    for w in windows:
        writer.writerow([w["index"], w["start"], w["count"],
                         _fmt(w["sum"]), _fmt(w["mean"]),
                         _fmt(w["min"]), _fmt(w["max"])])
    return buf.getvalue()


def main(argv=None):
    ap = argparse.ArgumentParser(description="JSONL sliding-window numeric summariser")
    ap.add_argument("path", nargs="?", default="-", help="input .jsonl file, or - for stdin (default)")
    ap.add_argument("--field", default="value", help="numeric field name, dotted path allowed (default: value)")
    ap.add_argument("--window", type=int, default=3, help="window size (default: 3)")
    ap.add_argument("--step", type=int, default=1, help="stride between sliding windows, must be >= 1 (default: 1)")
    ap.add_argument("--skip-bad", action="store_true", help="skip bad lines instead of erroring")
    ap.add_argument("--json", action="store_true", help="JSON output (equivalent to --format json)")
    ap.add_argument("--format", choices=["text", "json", "csv"], default=None,
                    help="output format: text, json or csv (default: text; --json selects json)")
    args = ap.parse_args(argv)
    if args.window < 1:
        ap.error("--window must be >= 1")
    if args.step < 1:
        ap.error("--step must be >= 1")
    if not args.field.strip():
        ap.error("--field must be non-empty")
    fmt = args.format
    if args.json:
        if fmt is not None and fmt != "json":
            ap.error("--json conflicts with --format %s" % fmt)
        fmt = "json"
    if fmt is None:
        fmt = "text"
    try:
        if args.path == "-":
            lines = sys.stdin.read().splitlines()
        else:
            with open(args.path, encoding="utf-8-sig") as f:
                lines = f.read().splitlines()
    except OSError as e:
        print("error: cannot read %s: %s" % (args.path, e), file=sys.stderr)
        return 2
    try:
        values, skipped = extract_values(lines, args.field, args.skip_bad)
    except ValueError as e:
        if fmt == "json":
            print(json.dumps({"ok": False, "errors": [str(e)]}, indent=2))
        else:
            print("error: %s" % e, file=sys.stderr)
        return 2
    windows = summarize(values, args.window, args.step)
    if fmt == "json":
        print(json.dumps({"ok": True, "field": args.field, "window": args.window, "step": args.step,
                          "values": len(values), "skipped": skipped, "windows": windows}, indent=2))
    elif fmt == "csv":
        sys.stdout.write(render_csv(windows))
    else:
        for w in windows:
            print("window %d [%d:%d] count=%d sum=%s mean=%s min=%s max=%s" % (
                w["index"], w["start"], w["end"], w["count"],
                _fmt(w["sum"]), _fmt(w["mean"]), _fmt(w["min"]), _fmt(w["max"])))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
