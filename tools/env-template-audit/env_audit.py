#!/usr/bin/env python3
"""Audit an .env.example-style template against code that reads env vars.

Stdlib-only, offline, read-only. Flags malformed/duplicate lines, values
that look like real secrets on secret-named keys, keys referenced in code
but not defined in the template, and template keys unused by the code.
Placeholders and ${...} references are not secrets. Inputs are data only.
Exit: 0 clean, 1 findings, 2 usage errors.
"""
import json, re, sys
from pathlib import Path

__all__ = ["parse_env", "extract_refs", "audit", "main", "PLACEHOLDERS"]

PLACEHOLDERS = {"", "example", "placeholder", "changeme", "change-me", "your-key-here", "your_key_here", "todo", "xxx", "xxxx", "redacted", "none", "null"}
_SECRET_NAME = re.compile(r"(SECRET|TOKEN|PASSWORD|PASSWD|API[_-]?KEY|PRIVATE[_-]?KEY|CREDENTIAL|AUTH)", re.I)
_KEY_RX = re.compile(r"^[A-Za-z_][A-Za-z0-9_.]*$")
# code reference patterns
_REF_RES = [
    re.compile(r"(?:os\.environ|environ)\.get\(\s*['\"]([A-Za-z_][A-Za-z0-9_.]*)['\"]"),
    re.compile(r"(?:os\.getenv|getenv)\(\s*['\"]([A-Za-z_][A-Za-z0-9_.]*)['\"]"),
    re.compile(r"(?:os\.environ|environ)\[\s*['\"]([A-Za-z_][A-Za-z0-9_.]*)['\"]\s*\]"),
    re.compile(r"process\.env\.([A-Za-z_][A-Za-z0-9_]*)")
    ,re.compile(r"process\.env\[\s*['\"]([A-Za-z_][A-Za-z0-9_.]*)['\"]\s*\]"),
    re.compile(r"import\.meta\.env\.([A-Za-z_][A-Za-z0-9_]*)") ,
    re.compile(r"import\.meta\.env\[\s*['\"]([A-Za-z_][A-Za-z0-9_.]*)['\"]\s*\]"),
]

def _is_placeholder(v):
    s = str(v).strip().strip('"\'')
    low = s.lower()
    if low in PLACEHOLDERS: return True
    if low.startswith(("your-", "your_", "<", "$", "example-", "example_", "placeholder", "todo")): return True
    if set(s) <= set("xX*-_. "): return True
    if "${" in s or "$" in s: return True
    return False

def _looks_real(v):
    s = str(v).strip().strip('"\'')
    if _is_placeholder(s): return False
    if len(s) >= 16 and len(set(s)) >= 6: return True
    # key-like prefixes without embedding any real credential format
    if re.match(r"^(sk|pk|rk|ghp|gho|xox[baprs])[-_]", s): return True
    if len(s) >= 12 and " " not in s and not _KEY_RX.match(s): return True
    return False

def parse_env(text):
    """Return (entries, problems, warnings). entries: list of dicts line/key/value."""
    entries, problems, warnings = [], [], []
    seen = {}
    for n, raw in enumerate(str(text).splitlines(), 1):
        line = raw.strip()
        if not line or line.lstrip().startswith("#"): continue
        if line.startswith("export "): line = line[7:].lstrip()
        if "=" not in line:
            problems.append("line %d: malformed (no '='): %r" % (n, raw.strip()[:60])); continue
        key, _, val = line.partition("=")
        key = key.strip()
        if not _KEY_RX.match(key):
            problems.append("line %d: bad key %r" % (n, key)); continue
        val = val.strip()
        # strip trailing comment only when preceded by space and value unquoted
        if val and val[0] not in "\"'":
            val = val.split(" #", 1)[0].rstrip()
        if key in seen:
            warnings.append("line %d: duplicate key %s (first on line %d)" % (n, key, seen[key]))
        else:
            seen[key] = n
        entries.append({"line": n, "key": key, "value": val})
        if _SECRET_NAME.search(key) and _looks_real(val):
            problems.append("line %d: %s looks like a real secret; replace with a placeholder" % (n, key))
    return entries, problems, warnings

def extract_refs(text):
    refs = {}
    s = str(text)
    for rx in _REF_RES:
        for m in rx.finditer(s):
            refs.setdefault(m.group(1), s.count("\n", 0, m.start()) + 1)
    return refs

def audit(env_text, code_texts=None):
    """code_texts: dict label->text or None. Returns report dict."""
    entries, problems, warnings = parse_env(env_text)
    defined = {}
    for e in entries: defined.setdefault(e["key"], e["line"])
    referenced = {}
    if code_texts:
        for label, txt in code_texts.items():
            for k, ln in extract_refs(txt).items():
                referenced.setdefault(k, "%s:%d" % (label, ln))
    missing = sorted(set(referenced) - set(defined))
    unused = sorted(set(defined) - set(referenced)) if code_texts else []
    for k in missing:
        problems.append("referenced in code but not in env template: %s (%s)" % (k, referenced[k]))
    for k in unused:
        warnings.append("defined in env template but not referenced in supplied code: %s" % k)
    return {"defined": dict(sorted(defined.items())), "referenced": dict(sorted(referenced.items())), "missing": missing, "unused": unused, "problems": problems, "warnings": warnings, "ok": not problems}

def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    fmt, targets = "text", []
    i = 0
    while i < len(argv):
        a = argv[i]
        if a in ("-h", "--help"):
            print("usage: env_audit.py [--format text|json] ENV_TEMPLATE [CODE_FILE...]"); return 0
        elif a == "--format":
            i += 1
            if i >= len(argv): print("missing value for --format", file=sys.stderr); return 2
            fmt = argv[i]
        elif a.startswith("--format="): fmt = a.split("=",1)[1]
        elif a.startswith("-"): print("unknown option: %s" % a, file=sys.stderr); return 2
        else: targets.append(a)
        i += 1
    if fmt not in ("text", "json") or not targets:
        print("usage: env_audit.py [--format text|json] ENV_TEMPLATE [CODE_FILE...]", file=sys.stderr); return 2
    if not Path(targets[0]).is_file():
        print("unreadable env template: %s" % targets[0], file=sys.stderr); return 2
    code = {}
    for t in targets[1:]:
        if not Path(t).is_file(): print("unreadable code file: %s" % t, file=sys.stderr); return 2
        code[t] = Path(t).read_text(encoding="utf-8", errors="replace")
    rep = audit(Path(targets[0]).read_text(encoding="utf-8", errors="replace"), code if len(targets) > 1 else None)
    if fmt == "json":
        print(json.dumps(rep, indent=2))
    else:
        for w in rep["warnings"]: print("WARNING " + w)
        for p in rep["problems"]: print("PROBLEM " + p, file=sys.stderr)
        if rep["ok"] and not rep["warnings"]: print("ok")
        elif rep["ok"]: print("ok (warnings only)")
    return 1 if rep["problems"] else 0

if __name__ == "__main__":
    sys.exit(main())
