#!/usr/bin/env python3
"""Offline .env file checker, stdlib-only. Inputs are data only.

Checks: missing '=', empty/invalid key names, duplicate keys,
unterminated quoted values, NUL bytes and invalid UTF-8.
Comments (#) and blank lines are allowed. An optional 'export'
prefix and spaces around '=' are allowed. Exit: 0 clean,
1 findings, 2 usage.
"""
import json, re, sys
from pathlib import Path
__all__ = ["check_text", "check_bytes", "check_file", "parse_env", "parse_text", "validate_env", "validate", "check_env", "lint_env", "main"]
_KEY_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")

def parse_env(text, filename=""):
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
        value = value.strip()
        if not key:
            problems.append("line %d: empty key" % lineno)
            continue
        if not _KEY_RE.match(key):
            problems.append("line %d: invalid key name %r" % (lineno, key))
        if key in entries:
            problems.append("line %d: duplicate key %r" % (lineno, key))
        if value[:1] in ("\"", "'"):
            quote = value[0]
            if len(value) < 2 or not value.endswith(quote):
                problems.append("line %d: unterminated quoted value for %r" % (lineno, key))
            else:
                value = value[1:-1]
        elif value.endswith(("\"", "'")) and value[:1] not in ("\"", "'"):
            problems.append("line %d: unterminated quoted value for %r" % (lineno, key))
        if key not in entries:
            order.append(key)
        entries[key] = value
    return {"ok": not problems, "problems": problems, "warnings": warnings, "entries": entries, "order": order, "keys": list(order), "count": len(order), "file": filename}

def check_text(text, filename=""):
    return parse_env(text, filename=filename)

def check_bytes(data, filename=""):
    return parse_env(data, filename=filename)

def check_file(path):
    p = Path(path)
    try:
        data = p.read_bytes()
    except OSError as exc:
        return {"ok": False, "problems": ["unreadable input: %s" % exc], "warnings": [], "entries": {}, "order": [], "keys": [], "count": 0, "file": str(path)}
    rep = parse_env(data, filename=str(path))
    rep["file"] = str(path)
    return rep

validate_env = check_text
validate = check_text
check_env = check_text
lint_env = check_text
parse_text = parse_env

def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    fmt, pos = "text", []
    i = 0
    while i < len(argv):
        a = argv[i]
        if a in ("-h", "--help"):
            print("usage: env_check.py [--format text|json] FILE..."); return 0
        elif a == "--format":
            i += 1; fmt = argv[i] if i < len(argv) else ""
        elif a.startswith("--format="): fmt = a.split("=", 1)[1]
        elif a.startswith("-"): print("unknown option: %s" % a, file=sys.stderr); return 2
        else: pos.append(a)
        i += 1
    if fmt not in ("text", "json") or not pos:
        print("usage: env_check.py [--format text|json] FILE...", file=sys.stderr); return 2
    reports = []
    for p in pos:
        if not Path(p).is_file():
            print("unreadable input: %s" % p, file=sys.stderr); return 2
        reports.append(check_file(p))
    ok = all(r["ok"] for r in reports)
    if fmt == "json":
        print(json.dumps({"ok": ok, "files": reports}, indent=2))
    else:
        for r in reports:
            if r["ok"]:
                print("ok %s (%d entries)" % (r["file"], r["count"]))
            else:
                for p in r["problems"]: print("PROBLEM %s: %s" % (r["file"], p), file=sys.stderr)
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main())
