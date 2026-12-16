#!/usr/bin/env python3
"""Check a TOML config against a small JSON schema, offline.

Stdlib-only. Schema keys (all optional):
  required: list of dotted paths that must be present
  types:    {dotted path: string|int|float|bool|array|table}
  enums:    {dotted path: [allowed values]}
  ranges:   {dotted path: [min, max]} for numeric values
  allowed:  list of dotted leaf paths; any other leaf key is a problem
Inputs are data only. Exit: 0 ok, 1 findings, 2 parse/usage errors.
"""
import json, sys
from pathlib import Path
try:
    import tomllib
except ModuleNotFoundError:
    try:
        import tomli as tomllib
    except ModuleNotFoundError:
        tomllib = None
__all__ = ["load_toml", "load_schema", "flatten", "resolve", "check", "main"]
_TYPENAMES = ("string", "int", "float", "bool", "array", "table")
def _typename(v):
    if isinstance(v, bool): return "bool"
    if isinstance(v, str): return "string"
    if isinstance(v, int): return "int"
    if isinstance(v, float): return "float"
    if isinstance(v, list): return "array"
    if isinstance(v, dict): return "table"
    return type(v).__name__
def load_toml(path):
    if tomllib is None: raise RuntimeError("tomllib unavailable (need Python 3.11+)")
    with open(path, "rb") as f: return tomllib.load(f)
def load_schema(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, dict): raise ValueError("schema must be a JSON object")
    return data
def flatten(d, prefix=""):
    out = {}
    if isinstance(d, dict):
        if not d and prefix: out[prefix] = d
        for k, v in d.items():
            p = "%s.%s" % (prefix, k) if prefix else str(k)
            out.update(flatten(v, p))
    else:
        out[prefix] = d
    return out
def resolve(d, path):
    cur = d
    for part in path.split("."):
        if not isinstance(cur, dict) or part not in cur: return None, False
        cur = cur[part]
    return cur, True
def check(data, schema):
    problems = []
    schema = schema or {}
    for path in schema.get("required", []) or []:
        if not resolve(data, str(path))[1]: problems.append("missing required: %s" % path)
    for path, want in (schema.get("types") or {}).items():
        if want not in _TYPENAMES: problems.append("bad schema type %r for %s" % (want, path)); continue
        v, found = resolve(data, path)
        if not found: continue
        got = _typename(v)
        if want == "float" and got == "int": continue
        if got != want: problems.append("type mismatch %s: want %s got %s" % (path, want, got))
    for path, options in (schema.get("enums") or {}).items():
        v, found = resolve(data, path)
        if found and v not in options: problems.append("enum mismatch %s: %r not in %r" % (path, v, options))
    for path, bounds in (schema.get("ranges") or {}).items():
        v, found = resolve(data, path)
        if not found: continue
        if isinstance(v, bool) or not isinstance(v, (int, float)):
            problems.append("range check on non-number %s: %r" % (path, v)); continue
        try: lo, hi = bounds[0], bounds[1]
        except Exception: problems.append("bad schema range for %s: %r" % (path, bounds)); continue
        if v < lo or v > hi: problems.append("out of range %s: %r not in [%r, %r]" % (path, v, lo, hi))
    allowed = schema.get("allowed")
    if allowed is not None:
        allowed = set(str(x) for x in allowed)
        for leaf in flatten(data):
            if leaf not in allowed: problems.append("unknown key: %s" % leaf)
    return problems
def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    fmt, pos = "text", []
    i = 0
    while i < len(argv):
        a = argv[i]
        if a in ("-h", "--help"):
            print("usage: toml_check.py [--format text|json] CONFIG.toml SCHEMA.json"); return 0
        elif a == "--format":
            i += 1; fmt = argv[i] if i < len(argv) else ""
        elif a.startswith("--format="): fmt = a.split("=", 1)[1]
        elif a.startswith("-"): print("unknown option: %s" % a, file=sys.stderr); return 2
        else: pos.append(a)
        i += 1
    if fmt not in ("text", "json") or len(pos) != 2:
        print("usage: toml_check.py [--format text|json] CONFIG.toml SCHEMA.json", file=sys.stderr); return 2
    if not Path(pos[0]).is_file() or not Path(pos[1]).is_file():
        print("unreadable input: %s" % pos, file=sys.stderr); return 2
    try:
        data = load_toml(pos[0]); schema = load_schema(pos[1])
    except Exception as e:
        print("PROBLEM %s" % e, file=sys.stderr); return 2
    problems = check(data, schema)
    ok = not problems
    if fmt == "json":
        print(json.dumps({"ok": ok, "problems": problems, "config": pos[0]}, indent=2))
    elif ok:
        print("ok %s" % pos[0])
    else:
        for p in problems: print("PROBLEM %s" % p, file=sys.stderr)
    return 0 if ok else 1
if __name__ == "__main__":
    sys.exit(main())
