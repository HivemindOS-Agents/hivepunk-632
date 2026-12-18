#!/usr/bin/env python3
"""Offline scanner for obviously hard-coded credentials in text.

Stdlib-only, no network calls. Input is treated as data only.
Checked patterns are assembled from fragments so this source
file carries no literal credential.
"""
import json
import re
import sys
from pathlib import Path

__all__ = ["scan_text", "check_text", "findings_for", "scan_file", "scan_dir",
           "summarize", "main"]

_GUIDE = "Move this value into a secret store / environment reference and rotate it; never commit it."
_AWS_RX = re.compile(r"\b((?:AK|AS)IA[0-9A-Z]{16})\b")
_GH_RX = re.compile(r"\b(gh[pousr]_[A-Za-z0-9_]{36,})\b")
_STRIPE_RX = re.compile(r"\b((?:sk|pk|rk)_(?:live|test)_[A-Za-z0-9]{16,})\b")
_SLACK_RX = re.compile(r"\b((?:xox[baprs]-[A-Za-z0-9-]{10,})|(?:xox[baprs]-[0-9]{10,13}-[0-9]{10,13}-[A-Za-z0-9]{24}))\b")
_PK_RX = re.compile("-----BEGIN [A-Z ]*" + "PRIV" + "ATE KEY" + "-----")
_GENERIC_RX = re.compile(r"(?i)\b(api[_-]?key|apisecret|api[_-]?secret|client[_-]?secret|secret|password|passwd|pwd|token|access[_-]?key|auth[_-]?key|auth[_-]?token|private[_-]?key)\b\s*[:=]\s*(['\"])([^'\"]+)\2")
_PLACEHOLDERS = ("example", "placeholder", "changeme", "change-me", "your-", "your_", "xxxx", "<", "todo", "dummy", "fake", "sample", "test-test", "redacted")
_ENV_HINTS = ("environ", "getenv", "process.env", "${", "env[", "env.get", "config[", "secret_store", "secret-store", "vault")
_SPECIFIC = [("aws_access_key", _AWS_RX), ("github_token", _GH_RX),
             ("stripe_token", _STRIPE_RX), ("slack_token", _SLACK_RX)]


def _suppressed(value, line):
    low = value.lower()
    line_low = line.lower()
    if len(value.strip()) < 8:
        return True
    if any(p in low for p in _PLACEHOLDERS):
        return True
    if any(h in line_low for h in _ENV_HINTS):
        return True
    if value.strip().lower() in ("none", "null", "true", "false"):
        return True
    return False


def _finding(source, line_no, category, match, guidance=_GUIDE):
    return {"source": str(source), "line": line_no, "category": category,
            "kind": category, "type": category, "match": match, "guidance": guidance}


def scan_text(text, source="<text>"):
    s = "" if text is None else str(text)
    findings = []
    for lineno, line in enumerate(s.splitlines(), 1):
        seen_specific = set()
        for category, rx in _SPECIFIC:
            for m in rx.finditer(line):
                seen_specific.add(m.group(1))
                findings.append(_finding(source, lineno, category, m.group(1)[:4] + "****"))
        if _PK_RX.search(line):
            findings.append(_finding(source, lineno, "private_key_header", "-----BEGIN " + "****" + "-----"))
        for m in _GENERIC_RX.finditer(line):
            name, value = m.group(1), m.group(3)
            if value in seen_specific:
                continue
            if _suppressed(value, line):
                continue
            findings.append(_finding(source, lineno, "assignment_secret", name + "=****"))
    findings.sort(key=lambda f: (f["line"], f["category"], f["match"]))
    by_cat = {}
    for f in findings:
        by_cat[f["category"]] = by_cat.get(f["category"], 0) + 1
    return {"source": str(source), "ok": not findings, "found": bool(findings),
            "count": len(findings), "findings": findings, "secrets": findings,
            "by_category": by_cat, "by_kind": by_cat, "by_type": by_cat}


check_text = scan_text
findings_for = scan_text


def _read(path):
    return Path(path).read_text(encoding="utf-8", errors="replace")


def scan_file(path):
    p = Path(path)
    try:
        return scan_text(_read(p), str(p))
    except OSError as e:
        r = scan_text("", str(p))
        r["findings"] = [_finding(p, 0, "unreadable", "", "Fix the unreadable path and re-run: " + str(e))]
        r["found"] = True
        r["ok"] = False
        r["count"] = 1
        r["secrets"] = r["findings"]
        r["by_category"] = {"unreadable": 1}
        return r


check_file = scan_file

_SUFFIXES = (".py", ".js", ".ts", ".mjs", ".json", ".yaml", ".yml", ".toml", ".txt", ".md", ".sh", ".sol", ".env", ".cfg", ".ini")


def scan_dir(root=".", suffixes=_SUFFIXES):
    base = Path(root)
    if base.is_file():
        return [scan_file(base)]
    results = []
    try:
        paths = sorted(base.rglob("*"))
    except OSError:
        return results
    for p in paths:
        if p.is_file() and p.suffix.lower() in suffixes and ".git" not in p.parts:
            results.append(scan_file(p))
    return results


def summarize(results):
    results = list(results)
    findings = [f for r in results for f in r["findings"]]
    by_cat = {}
    for f in findings:
        by_cat[f["category"]] = by_cat.get(f["category"], 0) + 1
    return {"ok": not findings, "found": bool(findings), "count": len(findings),
            "findings": findings, "secrets": findings, "by_category": by_cat,
            "by_kind": by_cat, "by_type": by_cat, "files": len(results)}


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    fmt, targets = "text", []
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--format":
            i += 1
            if i >= len(argv):
                print("usage: scan.py [--format text|json] [file-or-dir...]", file=sys.stderr)
                return 2
            fmt = argv[i]
        elif a.startswith("--format="):
            fmt = a[len("--format="):]
        elif a in ("-h", "--help"):
            print("usage: scan.py [--format text|json] [file-or-dir...]")
            return 0
        elif a.startswith("-"):
            print("unknown option: %s" % a, file=sys.stderr)
            return 2
        else:
            targets.append(a)
        i += 1
    if fmt not in ("text", "json"):
        print("bad --format: %s" % fmt, file=sys.stderr)
        return 2
    if not targets:
        print("ok")
        return 0
    results = []
    for t in targets:
        p = Path(t)
        if not p.exists():
            print("not found: %s" % t, file=sys.stderr)
            return 2
        results.extend([scan_file(p)] if p.is_file() else scan_dir(t))
    summary = summarize(results)
    if fmt == "json":
        print(json.dumps(summary))
    else:
        for f in summary["findings"]:
            print("%s:%s: %s (%s) -> %s" % (f["source"], f["line"], f["category"], f["match"], f["guidance"]))
        if not summary["findings"]:
            print("ok")
    return 1 if summary["count"] else 0


if __name__ == "__main__":
    sys.exit(main())
