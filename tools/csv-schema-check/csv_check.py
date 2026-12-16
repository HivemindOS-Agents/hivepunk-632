#!/usr/bin/env python3
"""Validate a CSV file against a small JSON schema, offline.

Stdlib-only. Schema keys (all optional):
  required: list of column names that must be in the header
  types:    {column: string|int|float|bool}
  enums:    {column: [allowed string values]}
  ranges:   {column: [min, max]} for numeric values (int/float columns)
  regex:    {column: pattern} matched with re.fullmatch against the cell
  allow_extra: bool, default false; if false, header columns not in
               required/types/enums/ranges/regex are reported as extra
Empty cells fail any declared type/enum/regex/range check for that
column; an empty cell in an undeclared column is ignored. Inputs are
data only. Exit: 0 ok, 1 findings, 2 parse/usage errors.
"""
import csv, json, re, sys
from pathlib import Path
__all__ = ["load_schema", "check_header", "check_rows", "check_csv", "main"]
_TYPES = ("string", "int", "float", "bool")
_BOOL = {"true", "false", "1", "0", "yes", "no"}
_INT_RE = re.compile(r"^[+-]?\d+$")

def load_schema(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("schema must be a JSON object")
    return data

def _parse_number(value, kind):
    if kind == "int":
        if not _INT_RE.match(value.strip()):
            return None
        return int(value.strip())
    try:
        num = float(value.strip())
    except ValueError:
        return None
    if num != num or num in (float("inf"), float("-inf")):
        return None
    return num

def _declared_columns(schema):
    cols = set(schema.get("required") or [])
    for key in ("types", "enums", "ranges", "regex"):
        cols.update((schema.get(key) or {}).keys())
    return cols

def check_header(header, schema):
    problems = []
    if header is None:
        return ["empty CSV: no header row"]
    seen = set()
    for name in header:
        if name in seen:
            problems.append("duplicate column: %s" % name)
        seen.add(name)
    for col in schema.get("required") or []:
        if col not in seen:
            problems.append("missing required column: %s" % col)
    if not schema.get("allow_extra", False):
        declared = _declared_columns(schema)
        for name in header:
            if name not in declared:
                problems.append("extra column: %s" % name)
    for col, kind in (schema.get("types") or {}).items():
        if kind not in _TYPES:
            problems.append("bad schema type %r for %s" % (kind, col))
    return problems

def check_rows(header, rows, schema):
    problems = []
    types = schema.get("types") or {}
    enums = schema.get("enums") or {}
    ranges = schema.get("ranges") or {}
    regexes = schema.get("regex") or {}
    compiled = {}
    for col, pat in regexes.items():
        try:
            compiled[col] = re.compile(pat)
        except re.error as exc:
            problems.append("bad schema regex for %s: %s" % (col, exc))
    index = {}
    for i, name in enumerate(header or []):
        index.setdefault(name, i)
    for lineno, row in enumerate(rows, 2):
        if row is None:
            continue
        if len(row) != len(header or []):
            problems.append("row %d: expected %d fields got %d" % (lineno, len(header or []), len(row)))
        for col in set(types) | set(enums) | set(ranges) | set(compiled):
            if col not in index:
                continue
            pos = index[col]
            value = row[pos] if pos < len(row) else ""
            if col in types:
                kind = types[col]
                if value == "":
                    problems.append("row %d col %r: empty value fails type %s" % (lineno, col, kind))
                elif kind == "bool" and value.strip().lower() not in _BOOL:
                    problems.append("row %d col %r: %r is not a bool" % (lineno, col, value))
                elif kind in ("int", "float") and _parse_number(value, kind) is None:
                    problems.append("row %d col %r: %r is not a %s" % (lineno, col, value, kind))
            if col in enums and value not in enums[col]:
                problems.append("row %d col %r: %r not in enum %r" % (lineno, col, value, enums[col]))
            if col in compiled and (value == "" or not compiled[col].fullmatch(value)):
                problems.append("row %d col %r: %r does not match regex %r" % (lineno, col, value, regexes[col]))
            if col in ranges:
                bounds = ranges[col]
                kind = types.get(col, "float")
                num = _parse_number(value, kind) if value != "" else None
                if num is None:
                    if col not in types:
                        problems.append("row %d col %r: %r is not numeric for range check" % (lineno, col, value))
                else:
                    try:
                        lo, hi = bounds[0], bounds[1]
                    except Exception:
                        problems.append("bad schema range for %s: %r" % (col, bounds))
                    else:
                        if num < lo or num > hi:
                            problems.append("row %d col %r: %r out of range [%r, %r]" % (lineno, col, value, lo, hi))
    return problems

def check_csv(path, schema):
    with open(path, newline="", encoding="utf-8") as fh:
        reader = csv.reader(fh)
        try:
            header = next(reader)
        except StopIteration:
            header = None
        rows = list(reader) if header is not None else []
    problems = check_header(header, schema)
    if header is not None:
        problems = problems + check_rows(header, rows, schema)
    return {"ok": not problems, "problems": problems, "file": str(path), "header": header, "rows": len(rows)}

def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    fmt, pos = "text", []
    i = 0
    while i < len(argv):
        a = argv[i]
        if a in ("-h", "--help"):
            print("usage: csv_check.py [--format text|json] DATA.csv SCHEMA.json"); return 0
        elif a == "--format":
            i += 1; fmt = argv[i] if i < len(argv) else ""
        elif a.startswith("--format="): fmt = a.split("=", 1)[1]
        elif a.startswith("-"): print("unknown option: %s" % a, file=sys.stderr); return 2
        else: pos.append(a)
        i += 1
    if fmt not in ("text", "json") or len(pos) != 2:
        print("usage: csv_check.py [--format text|json] DATA.csv SCHEMA.json", file=sys.stderr); return 2
    if not Path(pos[0]).is_file() or not Path(pos[1]).is_file():
        print("unreadable input: %s" % pos, file=sys.stderr); return 2
    try:
        schema = load_schema(pos[1]); report = check_csv(pos[0], schema)
    except Exception as e:
        print("PROBLEM %s" % e, file=sys.stderr); return 2
    if fmt == "json":
        print(json.dumps(report, indent=2))
    elif report["ok"]:
        print("ok %s (%d rows)" % (pos[0], report["rows"]))
    else:
        for p in report["problems"]: print("PROBLEM %s" % p, file=sys.stderr)
    return 0 if report["ok"] else 1

if __name__ == "__main__":
    sys.exit(main())
