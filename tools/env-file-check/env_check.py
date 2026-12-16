#!/usr/bin/env python3
"""Validate a .env file, offline. Stdlib-only.

Checks: KEY format, duplicate keys, missing '=', empty or
whitespace-only values, unquoted spaces, quote balance.
Optional JSON schema: {"required": [KEY, ...]} (also accepts
"required_keys"). Values whose key looks secret
(PASSWORD/SECRET/TOKEN/API_KEY/PRIVATE_KEY/CREDENTIAL/AUTH)
and that are unquoted produce a warning, not a problem.
Inputs are data only. Exit: 0 clean, 1 findings, 2 parse/usage.
"""
import json, re, sys
from pathlib import Path
__all__ = ["parse_env", "check_env", "check_file", "load_schema", "main"]
KEY_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
SECRET_RE = re.compile(r"(PASSWORD|PASSWD|SECRET|TOKEN|API[_-]?KEY|PRIVATE[_-]?KEY|CREDENTIAL|AUTH)", re.I)

def load_schema(path):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("schema must be a JSON object")
    req = data.get("required", data.get("required_keys", []))
    if not isinstance(req, list) or not all(isinstance(x, str) for x in req):
        raise ValueError("schema required must be a list of strings")
    return {"required": list(req)}

def check_env(text, required=None):
    problems, warnings, entries = [], [], []
    seen = {}
    lines = text.splitlines()
    for lineno, raw in enumerate(lines, 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        body = line
        if body.startswith("export "):
            body = body[len("export "):].lstrip()
        if "=" not in body:
            problems.append("line %d: missing '=' in %r" % (lineno, line))
            continue
        key_part, value_part = body.split("=", 1)
        key = key_part.strip()
        value = value_part.strip()
        if not KEY_RE.match(key):
            problems.append("line %d: invalid key %r" % (lineno, key))
        if key in seen:
            problems.append("line %d: duplicate key %r (first at line %d)" % (lineno, key, seen[key]))
        else:
            seen[key] = lineno
        entries.append({"key": key, "line": lineno})
        if value == "":
            problems.append("line %d: key %r has empty value" % (lineno, key))
            continue
        if value_part.strip() == "" and value_part != "":
            problems.append("line %d: key %r has whitespace-only value" % (lineno, key))
            continue
        quoted = value[:1] in ("'", '"')
        if quoted:
            if len(value) < 2 or value[-1] != value[0]:
                problems.append("line %d: key %r has unbalanced quotes: %r" % (lineno, key, value))
            elif value[1:-1] == "":
                problems.append("line %d: key %r has empty quoted value" % (lineno, key))
        else:
            if "'" in value or '"' in value:
                problems.append("line %d: key %r has unbalanced quotes: %r" % (lineno, key, value))
            if " " in value or "\t" in value:
                problems.append("line %d: key %r has unquoted spaces: %r" % (lineno, key, value))
            if SECRET_RE.search(key):
                warnings.append("line %d: secret-looking key %r has unquoted value -- quote it or use a secrets store" % (lineno, key))
    for req in required or []:
        if req not in seen:
            problems.append("missing required key: %s" % req)
    return {"ok": not problems, "problems": problems, "warnings": warnings,
            "keys": [e["key"] for e in entries], "entries": entries, "lines": len(lines)}

def parse_env(text, required=None):
    return check_env(text, required)

def check_file(path, schema=None):
    text = Path(path).read_text(encoding="utf-8")
    required = (schema or {}).get("required") if schema else None
    rep = check_env(text, required)
    rep["file"] = str(path)
    return rep

def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    fmt, schema_path, pos = "text", None, []
    i = 0
    while i < len(argv):
        a = argv[i]
        if a in ("-h", "--help"):
            print("usage: env_check.py [--format text|json] [--schema SCHEMA.json] FILE.env"); return 0
        elif a == "--format":
            i += 1; fmt = argv[i] if i < len(argv) else ""
        elif a.startswith("--format="): fmt = a.split("=", 1)[1]
        elif a == "--schema":
            i += 1; schema_path = argv[i] if i < len(argv) else None
        elif a.startswith("--schema="): schema_path = a.split("=", 1)[1]
        elif a.startswith("-"): print("unknown option: %s" % a, file=sys.stderr); return 2
        else: pos.append(a)
        i += 1
    if fmt not in ("text", "json") or len(pos) != 1:
        print("usage: env_check.py [--format text|json] [--schema SCHEMA.json] FILE.env", file=sys.stderr); return 2
    if not Path(pos[0]).is_file():
        print("unreadable input: %s" % pos[0], file=sys.stderr); return 2
    schema = None
    try:
        if schema_path:
            if not Path(schema_path).is_file():
                print("unreadable schema: %s" % schema_path, file=sys.stderr); return 2
            schema = load_schema(schema_path)
        rep = check_file(pos[0], schema)
    except Exception as e:
        print("PROBLEM %s" % e, file=sys.stderr); return 2
    if fmt == "json":
        print(json.dumps(rep, indent=2))
    elif rep["ok"]:
        print("ok %s (%d keys)" % (pos[0], len(rep["keys"])))
        for w in rep["warnings"]: print("WARNING %s" % w)
    else:
        for p in rep["problems"]: print("PROBLEM %s" % p, file=sys.stderr)
        for w in rep["warnings"]: print("WARNING %s" % w)
    return 0 if rep["ok"] else 1

if __name__ == "__main__":
    sys.exit(main())
