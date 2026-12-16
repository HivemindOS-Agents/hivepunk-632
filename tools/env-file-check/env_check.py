#!/usr/bin/env python3
"""Offline .env file checker, stdlib-only. Inputs are data only.

Checks: missing '=', empty/invalid key names, empty values,
unquoted spaces, unbalanced quotes, duplicate keys, missing
required keys, NUL bytes and invalid UTF-8. Secret-looking keys
with unquoted values produce warnings (not problems).
Comments (#) and blank lines are allowed. An optional 'export'
prefix and spaces around '=' are allowed. Exit: 0 clean,
1 findings, 2 usage.
"""
import json, re, sys
from pathlib import Path
__all__ = ["check_text", "check_bytes", "check_file", "parse_env", "parse_text", "validate_env", "validate", "check_env", "lint_env", "main"]
_KEY_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
_SECRET_RE = re.compile(r"(PASSWORD|PASSWD|SECRET|TOKEN|API[_-]?KEY|PRIVATE|CREDENTIAL|ACCESS[_-]?KEY)", re.I)

def _required_list(required):
    if not required:
        return []
    if isinstance(required, str):
        return [required]
    return list(required)

def parse_env(text, filename="", required=None):
    problems = []
    warnings = []
    entries = {}
    order = []
    if isinstance(text, bytes):
        try:
            text = text.decode("utf-8")
        except UnicodeDecodeError as exc:
            return {"ok": False, "problems": ["not valid UTF-8: %s" % exc], "warnings": warnings, "entries": {}, "order": [], "keys": [], "count": 0, "file": filename}
    if "\x00" in text:
        problems.append("contains NUL byte")
    for lineno, raw in enumerate(str(text).splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("export ") or line.startswith("export\t"):
            line = line[7:].strip()
        if "=" not in line:
            problems.append("line %d: missing '='" % lineno)
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        raw_value = value.strip()
        value = raw_value
        if not key:
            problems.append("line %d: invalid key: empty key" % lineno)
            continue
        if not _KEY_RE.match(key):
            problems.append("line %d: invalid key name %r" % (lineno, key))
        if key in entries:
            problems.append("line %d: duplicate key %r" % (lineno, key))
        quoted = raw_value[:1] in ("\"", "'")
        if raw_value == "":
            problems.append("line %d: empty value for %r" % (lineno, key))
        elif quoted:
            quote = raw_value[0]
            if len(raw_value) < 2 or not raw_value.endswith(quote):
                problems.append("line %d: unbalanced quotes for %r" % (lineno, key))
            else:
                value = raw_value[1:-1]
        else:
            if '"' in raw_value or "'" in raw_value:
                problems.append("line %d: unbalanced quotes for %r" % (lineno, key))
            if " " in raw_value or "\t" in raw_value:
                problems.append("line %d: unquoted spaces in value for %r" % (lineno, key))
        if key not in entries:
            order.append(key)
        entries[key] = value
        if _SECRET_RE.search(key) and not quoted and raw_value != "":
            warnings.append("secret-looking key %r has unquoted value" % key)
    for req in _required_list(required):
        if req not in entries:
            problems.append("missing required key: %s" % req)
    return {"ok": not problems, "problems": problems, "warnings": warnings, "entries": entries, "order": order, "keys": list(order), "count": len(order), "file": filename}

def check_text(text, filename="", required=None):
    return parse_env(text, filename=filename, required=required)

def check_bytes(data, filename="", required=None):
    return parse_env(data, filename=filename, required=required)

def check_file(path, required=None):
    p = Path(path)
    try:
        data = p.read_bytes()
    except OSError as exc:
        return {"ok": False, "problems": ["unreadable input: %s" % exc], "warnings": [], "entries": {}, "order": [], "keys": [], "count": 0, "file": str(path)}
    rep = parse_env(data, filename=str(path), required=required)
    rep["file"] = str(path)
    return rep

validate_env = check_text
validate = check_text
check_env = check_text
lint_env = check_text
parse_text = parse_env

def _load_schema(path):
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except Exception as exc:
        print("bad schema: %s" % exc, file=sys.stderr)
        return None
    if isinstance(data, list):
        return list(data)
    if isinstance(data, dict):
        req = data.get("required", data.get("required_keys", data.get("keys", [])))
        if not isinstance(req, list):
            print("bad schema: required must be a list", file=sys.stderr)
            return None
        return list(req)
    print("bad schema: expected object or list", file=sys.stderr)
    return None

def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    fmt, pos, schema_path = "text", [], None
    i = 0
    while i < len(argv):
        a = argv[i]
        if a in ("-h", "--help"):
            print("usage: env_check.py [--format text|json] [--schema FILE] FILE..."); return 0
        elif a == "--format":
            i += 1; fmt = argv[i] if i < len(argv) else ""
        elif a.startswith("--format="): fmt = a.split("=", 1)[1]
        elif a == "--schema":
            i += 1; schema_path = argv[i] if i < len(argv) else ""
            if not schema_path:
                print("usage: env_check.py [--format text|json] [--schema FILE] FILE...", file=sys.stderr); return 2
        elif a.startswith("--schema="): schema_path = a.split("=", 1)[1]
        elif a.startswith("-"): print("unknown option: %s" % a, file=sys.stderr); return 2
        else: pos.append(a)
        i += 1
    if fmt not in ("text", "json") or not pos:
        print("usage: env_check.py [--format text|json] [--schema FILE] FILE...", file=sys.stderr); return 2
    required = None
    if schema_path is not None:
        if not Path(schema_path).is_file():
            print("unreadable schema: %s" % schema_path, file=sys.stderr); return 2
        required = _load_schema(schema_path)
        if required is None:
            return 2
    reports = []
    for p in pos:
        if not Path(p).is_file():
            print("unreadable input: %s" % p, file=sys.stderr); return 2
        reports.append(check_file(p, required=required))
    ok = all(r["ok"] for r in reports)
    all_keys = []
    all_problems = []
    all_warnings = []
    for r in reports:
        for k in r["keys"]:
            if k not in all_keys:
                all_keys.append(k)
        all_problems.extend(r["problems"])
        all_warnings.extend(r["warnings"])
    if fmt == "json":
        print(json.dumps({"ok": ok, "files": reports, "keys": all_keys, "problems": all_problems, "warnings": all_warnings}, indent=2))
    else:
        for r in reports:
            if r["ok"]:
                print("ok %s (%d entries)" % (r["file"], r["count"]))
            for w in r["warnings"]:
                print("WARNING %s: %s" % (r["file"], w))
            if not r["ok"]:
                for p in r["problems"]: print("PROBLEM %s: %s" % (r["file"], p), file=sys.stderr)
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main())
