#!/usr/bin/env python3
"""Flag implausible authored physics:mass for three SimReady asset classes.

Offline, stdlib only. Input: JSON asset list/object, or text containing
physics:mass values. Editable default ranges (--config JSON overrides):
  air hose reel    3-50 kg
  utility knife    0.02-1.0 kg
  storage shelf    5-200 kg
These are deliberately wide first-pass plausibility bands, NOT confirmed
measurements of the real packages; see README.md.

Exit 0 = all masses plausible, 1 = any flagged, 2 = bad input/usage.
UNTESTED until host self-test passes (SELFTEST_OUTPUT.md).
"""
import json
import re
import sys

DEFAULT_RANGES = {
    "air hose reel": {"min_kg": 3.0, "max_kg": 50.0, "aliases": ["air hose reel", "hose reel"]},
    "utility knife": {"min_kg": 0.02, "max_kg": 1.0, "aliases": ["utility knife"]},
    "storage shelf": {"min_kg": 5.0, "max_kg": 200.0, "aliases": ["storage shelf", "shelf"]},
}
_UNIT_TO_KG = {"kg": 1.0, "kilogram": 1.0, "kilograms": 1.0, "g": 0.001, "gram": 0.001, "grams": 0.001, "lb": 0.45359237, "lbs": 0.45359237, "pound": 0.45359237, "pounds": 0.45359237}


def normalize(s):
    return re.sub(r"\s+", " ", str(s or "").strip().lower().replace("_", " ").replace("-", " "))


def resolve_class(raw, ranges):
    n = normalize(raw)
    if not n:
        raise ValueError("asset missing class/name")
    for canon, spec in ranges.items():
        if n == normalize(canon) or n in [normalize(a) for a in spec.get("aliases", [])]:
            return canon
    for canon, spec in ranges.items():
        names = [normalize(canon)] + [normalize(a) for a in spec.get("aliases", [])]
        if any(name and name in n for name in names):
            return canon
    raise ValueError("unknown asset class %r (known: %s)" % (raw, ", ".join(sorted(ranges))))


def to_kg(value, unit):
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        raise ValueError("mass value must be a number, got %r" % (value,))
    u = normalize(unit or "kg")
    if u not in _UNIT_TO_KG:
        raise ValueError("unknown mass unit %r" % (unit,))
    return float(value) * _UNIT_TO_KG[u]


def _extract_mass(obj):
    if not isinstance(obj, dict):
        return None
    for key in ("physics:mass", "mass_kg", "massKg", "authored_mass", "mass"):
        if key in obj and obj[key] is not None:
            v = obj[key]
            if isinstance(v, dict):
                num = v.get("value", v.get("mass"))
                if num is None:
                    raise ValueError("mass object %r has no numeric value" % (v,))
                return to_kg(num, v.get("unit", obj.get("mass_unit", "kg")))
            unit = obj.get("mass_unit", obj.get("unit"))
            if key == "mass_kg":
                unit = unit or "kg"
            return to_kg(v, unit or "kg")
    return None


def parse_json_assets(data, ranges):
    items = data
    if isinstance(data, dict) and isinstance(data.get("assets"), list):
        items = data["assets"]
    if not isinstance(items, list):
        raise ValueError("JSON input must be a list or an object with an 'assets' list")
    assets = []
    for i, item in enumerate(items):
        if not isinstance(item, dict):
            raise ValueError("asset %d is not an object" % i)
        raw_class = item.get("class") or item.get("asset_class") or item.get("asset_type") or item.get("name") or item.get("id")
        canon = resolve_class(raw_class, ranges)
        kg = _extract_mass(item)
        if kg is None:
            raise ValueError("asset %d (%s) has no mass" % (i, raw_class))
        assets.append({"name": str(item.get("name") or raw_class), "class": canon, "mass_kg": round(kg, 6)})
    return assets


def parse_text_assets(text, ranges):
    assets = []
    pattern = re.compile(r"physics:mass\b[^\n=]*=?\s*(-?\d+(?:\.\d+)?(?:e[+-]?\d+)?)\s*(kg|kilograms?|g|grams?|lbs?|pounds?)?", re.I)
    for line in text.splitlines():
        m = pattern.search(line)
        if not m:
            continue
        canon = resolve_class(line, ranges)
        assets.append({"name": line.strip()[:80], "class": canon, "mass_kg": round(to_kg(float(m.group(1)), m.group(2) or "kg"), 6)})
    return assets


def parse_assets(text, ranges):
    s = (text or "").strip()
    if not s:
        raise ValueError("no input")
    if s[0] in "[{":
        try:
            data = json.loads(s)
        except json.JSONDecodeError as e:
            raise ValueError("invalid JSON input: %s" % e)
        return parse_json_assets(data, ranges)
    return parse_text_assets(s, ranges)


def check_assets(assets, ranges):
    rows = []
    for a in assets:
        spec = ranges[a["class"]]
        lo, hi = float(spec["min_kg"]), float(spec["max_kg"])
        ok = lo <= a["mass_kg"] <= hi
        rows.append(dict(a, min_kg=lo, max_kg=hi, plausible=ok,
                         reason="ok" if ok else ("below minimum" if a["mass_kg"] < lo else "above maximum")))
    return {"assets": rows, "flagged": [r for r in rows if not r["plausible"]],
            "all_plausible": all(r["plausible"] for r in rows)}


def validate_ranges(ranges):
    if not isinstance(ranges, dict) or not ranges:
        raise ValueError("config must be a non-empty object of class ranges")
    for canon, spec in ranges.items():
        if not isinstance(spec, dict):
            raise ValueError("range for %r must be an object" % canon)
        lo, hi = spec.get("min_kg"), spec.get("max_kg")
        if not isinstance(lo, (int, float)) or not isinstance(hi, (int, float)) or lo < 0 or hi < lo:
            raise ValueError("range for %r needs 0 <= min_kg <= max_kg" % canon)
    return ranges


def _md_cell(value):
    return str(value).replace("\\", "/").replace("|", "\\|").replace("\n", " ").strip()


def _row_status(row):
    if row.get("status") == "unknown" or row.get("plausible") is None:
        return "unknown"
    return "clean" if row.get("plausible") else "flagged"


def build_report(result, ranges):
    rows = list(result.get("assets") or [])
    clean = [r for r in rows if _row_status(r) == "clean"]
    flagged = [r for r in rows if _row_status(r) == "flagged"]
    unknown = [r for r in rows if _row_status(r) == "unknown"]
    all_plausible = bool(result.get("all_plausible", not flagged and not unknown))
    lines = []
    lines.append("# physics:mass plausibility report")
    lines.append("")
    lines.append("Generated by `mass_check.py --report` from the same check results (offline, stdlib only).")
    lines.append("")
    lines.append("## Summary")
    lines.append("")
    lines.append("- Total assets checked: %d" % len(rows))
    lines.append("- Clean (plausible): %d" % len(clean))
    lines.append("- Flagged (outside plausible range): %d" % len(flagged))
    lines.append("- Unknown (unrecognised class): %d" % len(unknown))
    lines.append("- All plausible: %s" % all_plausible)
    lines.append("")
    lines.append("## Plausible ranges")
    lines.append("")
    lines.append("| class | min_kg | max_kg |")
    lines.append("|---|---|---|")
    for canon in sorted(ranges):
        spec = ranges[canon]
        lines.append("| %s | %g | %g |" % (_md_cell(canon), float(spec["min_kg"]), float(spec["max_kg"])))
    lines.append("")
    lines.append("## Flagged assets")
    lines.append("")
    if flagged:
        lines.append("| name | class | mass_kg | min_kg | max_kg | reason |")
        lines.append("|---|---|---|---|---|---|")
        for r in flagged:
            lines.append("| %s | %s | %g | %g | %g | %s |" % (
                _md_cell(r.get("name", "")), _md_cell(r.get("class", "")), float(r.get("mass_kg", 0)),
                float(r.get("min_kg", 0)), float(r.get("max_kg", 0)), _md_cell(r.get("reason", ""))))
    else:
        lines.append("No flagged assets.")
    lines.append("")
    if unknown:
        lines.append("## Unknown assets")
        lines.append("")
        lines.append("| name | class | mass_kg | reason |")
        lines.append("|---|---|---|---|")
        for r in unknown:
            lines.append("| %s | %s | %g | %s |" % (
                _md_cell(r.get("name", "")), _md_cell(r.get("class", "")), float(r.get("mass_kg", 0) or 0),
                _md_cell(r.get("reason", "unknown asset class"))))
        lines.append("")
    return "\n".join(lines)


def write_report(path, result, ranges):
    text = build_report(result, ranges)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    return text


def parse_args(args):
    o = {"json": False, "file": None, "config": None, "report": None}
    i = 0
    while i < len(args):
        a = args[i]
        if a == "--json":
            o["json"] = True; i += 1
        elif a in ("--file", "--config", "--report"):
            if i + 1 >= len(args) or not args[i + 1].strip():
                raise ValueError(a + " requires a value")
            o[a[2:]] = args[i + 1].strip(); i += 2
        elif a.startswith("--file=") or a.startswith("--config=") or a.startswith("--report="):
            k, v = a[2:].split("=", 1)
            if not v.strip():
                raise ValueError("--" + k + " requires a value")
            o[k] = v.strip(); i += 1
        else:
            raise ValueError("unknown argument: " + a)
    return o


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    try:
        o = parse_args(args)
        ranges = DEFAULT_RANGES
        if o["config"]:
            with open(o["config"], encoding="utf-8") as f:
                ranges = validate_ranges(json.load(f))
        if o["file"]:
            with open(o["file"], encoding="utf-8", errors="replace") as f:
                text = f.read()
        else:
            text = sys.stdin.read()
            if not text.strip():
                raise ValueError("no input: pass --file FILE or pipe assets on stdin")
        assets = parse_assets(text, ranges)
        if not assets:
            raise ValueError("no assets with physics:mass found in input")
        result = check_assets(assets, ranges)
        if o.get("report"):
            write_report(o["report"], result, ranges)
    except (ValueError, OSError) as e:
        print("usage: mass_check.py [--json] [--file FILE] [--config RANGES.json] [--report REPORT.md]", file=sys.stderr)
        print("error: %s" % e, file=sys.stderr)
        return 2
    if o["json"]:
        print(json.dumps(result, indent=2))
    else:
        for r in result["assets"]:
            print("%s (%s): mass %g kg, plausible %g-%g kg: %s" % (r["name"], r["class"], r["mass_kg"], r["min_kg"], r["max_kg"], "OK" if r["plausible"] else "FLAGGED - " + r["reason"]))
        print("all plausible: %s" % result["all_plausible"])
    return 0 if result["all_plausible"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
