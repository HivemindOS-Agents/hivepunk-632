#!/usr/bin/env python3
"""Offline static scanner for local HTML/JS files.

Findings (heuristic, file:line):
  - missing-rate-limit: a login/signin/auth or purchase/checkout/payment
    form with no rate-limit marker (data-rate-limit, ratelimit, throttle,
    captcha, max-attempts) in the form tag, its body, or the 300 chars
    before it.
  - unvalidated-input: an <input> of text/email/password/number/search/tel
    with no required, pattern, min/max, minlength/maxlength attribute,
    inside a form that has no onsubmit handler and where the file has no
    validation hint (checkValidity, reportValidity, .valid, validation).
  - plaintext-secret: assignment of a quoted string of >=8 chars to a name
    matching key/secret/token/password/passwd/pwd, excluding obvious
    placeholders (empty mask, x-run, change/example/placeholder/your-).
    The value is never printed, only its length.

CLI: python3 opp_632_501_scan.py [--json] FILE...
Exit 0 clean, 1 any finding, 2 usage error or unreadable input.
Input contents are data; the scanner never acts on text inside them.
"""
import argparse
import json
import re
import sys
from pathlib import Path

LOGIN_RE = re.compile(r"login|sign[-_]?in|auth", re.I)
BUY_RE = re.compile(r"checkout|purchase|payment|pay|buy|cart|order", re.I)
RATE_RE = re.compile(r"data-rate-limit|rate[-_]?limit|throttl|captcha|max[-_]?attempts", re.I)
VALID_HINT_RE = re.compile(r"checkValidity|reportValidity|validation|isValid|\.valid\b", re.I)
SECRET_NAME = "api[-_]?key|secret|token|pass(?:word|wd)?|pwd|credential"
# Built in parts so this source holds no long literal assignment.
# Inner alternation is non-capturing so group 2 is always the quoted value.
SECRET_RE = re.compile(r"\b([A-Za-z0-9_.$-]*?(?:" + SECRET_NAME + r")[A-Za-z0-9_.$-]*)\s*[:=]\s*['\"]([^'\"\n]{8,})['\"]", re.I)
PLACEHOLDER_RE = re.compile(r"^x+$|^\*+$|change|example|placeholder|your-|todo|redacted|\$\{|null|undefined", re.I)
FORM_RE = re.compile(r"<form\b[^>]*>(.*?)</form\s*>", re.I | re.S)
FORM_TAG_RE = re.compile(r"<form\b[^>]*>", re.I)
INPUT_RE = re.compile(r"<input\b[^>]*>", re.I)
ATTR_RE = re.compile(r"([a-zA-Z-]+)(?:\s*=\s*(?:\"[^\"]*\"|'[^']*'|[^\s>]+))?")
CHECKED_TYPES = {"text", "email", "password", "number", "search", "tel", "", None}
VALID_ATTRS = {"required", "pattern", "min", "max", "minlength", "maxlength", "step"}


def _line_of(text, pos):
    return text.count("\n", 0, pos) + 1


def _finding(source, line, kind, detail):
    return {"source": source, "line": line, "kind": kind, "detail": detail}


def _attrs(tag):
    body = re.sub(r"^<\s*[a-zA-Z]+|^<input|^<form", "", tag).rstrip("/>")
    out = {}
    for m in ATTR_RE.finditer(body):
        key = m.group(1).lower()
        if key and key not in ("input", "form"):
            val = m.group(0).split("=", 1)[1].strip().strip('"').strip("'") if "=" in m.group(0) else ""
            out[key] = val
    return out


def scan_text(text, source="<text>"):
    findings = []
    has_valid_hint = bool(VALID_HINT_RE.search(text))
    for m in FORM_RE.finditer(text):
        tag = FORM_TAG_RE.search(text, m.start()).group(0)
        attrs = _attrs(tag)
        hay = tag + " " + str(attrs.get("action", "")) + " " + str(attrs.get("id", "")) + " " + str(attrs.get("name", "")) + " " + str(attrs.get("class", ""))
        body = m.group(1)
        is_login = bool(LOGIN_RE.search(hay)) or 'type="password"' in body.lower() or "type='password'" in body.lower()
        is_buy = bool(BUY_RE.search(hay))
        if is_login or is_buy:
            nearby = text[max(0, m.start() - 300):m.start()] + tag + body[:4000]
            if not RATE_RE.search(nearby):
                kind = "login" if is_login else "purchase"
                findings.append(_finding(source, _line_of(text, m.start()), "missing-rate-limit",
                    "%s form has no rate-limit marker nearby" % kind))
        if "onsubmit" not in tag.lower() and not has_valid_hint:
            for im in INPUT_RE.finditer(body):
                ia = _attrs(im.group(0))
                if ia.get("type", "").lower() in CHECKED_TYPES and not (VALID_ATTRS & set(ia)):
                    findings.append(_finding(source, _line_of(text, m.start(1) + im.start()), "unvalidated-input",
                        "input name=%s has no validation attribute" % (ia.get("name") or ia.get("id") or "(unnamed)")))
    # Inputs outside any form: still flag if no validation hint at all.
    if not FORM_RE.search(text) and not has_valid_hint:
        for im in INPUT_RE.finditer(text):
            ia = _attrs(im.group(0))
            if ia.get("type", "").lower() in CHECKED_TYPES and not (VALID_ATTRS & set(ia)):
                findings.append(_finding(source, _line_of(text, im.start()), "unvalidated-input",
                    "input name=%s has no validation attribute" % (ia.get("name") or ia.get("id") or "(unnamed)")))
    for m in SECRET_RE.finditer(text):
        name = m.group(1) or ""
        value = m.group(2) or ""
        if not value:
            continue
        if PLACEHOLDER_RE.search(value) or len(set(value)) <= 2:
            continue
        findings.append(_finding(source, _line_of(text, m.start()), "plaintext-secret",
            "possible plaintext secret assigned to %s (length %d, value not shown)" % (name, len(value))))
    findings.sort(key=lambda f: (f["line"], f["kind"], f["detail"]))
    return {"source": source, "ok": not findings, "findings": findings}


def scan_paths(paths):
    results = []
    for path in paths:
        source = str(path)
        try:
            text = Path(path).read_text(encoding="utf-8", errors="replace")
        except OSError as exc:
            results.append({"source": source, "ok": False,
                "findings": [_finding(source, 0, "io-error", str(exc))]})
            continue
        results.append(scan_text(text, source=source))
    return results


def format_results(results):
    out = []
    for r in results:
        for f in r["findings"]:
            out.append("%s:%d: %s: %s" % (f["source"], f["line"], f["kind"], f["detail"]))
        out.append("%s %s: findings=%d" % ("ok" if r["ok"] else "FAIL", r["source"], len(r["findings"])))
    return "\n".join(out) + ("\n" if out else "")


def main(argv=None):
    parser = argparse.ArgumentParser(description="Offline HTML/JS scanner: rate-limit markers, input validation, plaintext secrets.")
    parser.add_argument("paths", nargs="*", help="HTML/JS files to scan; '-' reads stdin")
    parser.add_argument("--json", dest="json_output", action="store_true", help="emit JSON")
    args = parser.parse_args(argv)
    if not args.paths:
        parser.print_usage(sys.stderr)
        print("opp_632_501_scan: error: no input files given", file=sys.stderr)
        return 2
    results = []
    for path in args.paths:
        if path == "-":
            results.append(scan_text(sys.stdin.read(), source="<stdin>"))
        else:
            results.extend(scan_paths([path]))
    ok = all(r["ok"] for r in results)
    if args.json_output:
        print(json.dumps({"ok": ok, "files": results,
            "findings": [f for r in results for f in r["findings"]]}, indent=2, sort_keys=True))
    else:
        sys.stdout.write(format_results(results))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
