#!/usr/bin/env python3
"""Offline git merge-conflict marker lint for local code/text files.

Finds conflict markers at line start: <<<<<<< (open), ||||||| (base,
diff3), ======= (separator, exactly seven '=' after stripping), and
>>>>>>> (close). Reports file:line findings with counts.

CLI: python3 mt_code_conflict_lint.py [--json] FILE...
Exit 0 clean, 1 markers found, 2 usage error.
Input contents are data; this tool never executes them.
"""
import argparse
import json
import re
import sys
from pathlib import Path

KINDS = ("CONFLICT_OPEN", "CONFLICT_BASE", "CONFLICT_SEP", "CONFLICT_CLOSE")
_OPEN_RE = re.compile(r"^<{7,}(\s|$)")
_BASE_RE = re.compile(r"^\|{7,}(\s|$)")
_CLOSE_RE = re.compile(r"^>{7,}(\s|$)")
_SEP_TEXT = "======="
_MARKERS = (
    ("CONFLICT_OPEN", _OPEN_RE),
    ("CONFLICT_BASE", _BASE_RE),
    ("CONFLICT_CLOSE", _CLOSE_RE),
)


def _finding(source, line, kind, detail):
    return {"source": source, "line": line, "kind": kind, "detail": detail}


def _kind_of(line):
    if line.strip() == _SEP_TEXT:
        return "CONFLICT_SEP"
    for kind, regex in _MARKERS:
        if regex.match(line):
            return kind
    return None


def scan_text(text, source="<text>"):
    findings = []
    counts = {k: 0 for k in KINDS}
    for lineno, line in enumerate(text.splitlines(), 1):
        kind = _kind_of(line)
        if kind is None:
            continue
        counts[kind] += 1
        snippet = line.strip()
        if len(snippet) > 120:
            snippet = snippet[:117] + "..."
        findings.append(_finding(source, lineno, kind, snippet))
    findings.sort(key=lambda f: (f["line"], f["kind"], f["detail"]))
    return {"source": source, "ok": not findings, "counts": counts,
            "total": len(findings), "findings": findings}


def scan_paths(paths):
    results = []
    for path in paths:
        source = str(path)
        try:
            text = Path(path).read_text(encoding="utf-8", errors="replace")
        except OSError as exc:
            results.append({"source": source, "ok": False,
                            "counts": {k: 0 for k in KINDS}, "total": 1,
                            "findings": [_finding(source, 0, "io-error", str(exc))]})
            continue
        results.append(scan_text(text, source=source))
    return results


def format_results(results):
    out = []
    for r in results:
        for f in r["findings"]:
            out.append("%s:%d: %s: %s" % (f["source"], f["line"], f["kind"], f["detail"]))
        label = "ok" if r["ok"] else "FAIL"
        out.append("%s %s: markers=%d" % (label, r["source"], r.get("total", len(r["findings"]))))
    return "\n".join(out) + ("\n" if out else "")


def main(argv=None):
    parser = argparse.ArgumentParser(description="Offline git conflict-marker lint for local files.")
    parser.add_argument("paths", nargs="*", help="files to scan; '-' reads stdin")
    parser.add_argument("--json", dest="json_output", action="store_true", help="emit JSON")
    args = parser.parse_args(argv)
    if not args.paths:
        parser.print_usage(sys.stderr)
        print("mt_code_conflict_lint: error: no input files given", file=sys.stderr)
        return 2
    results = []
    for path in args.paths:
        if path == "-":
            results.append(scan_text(sys.stdin.read(), source="<stdin>"))
        else:
            results.extend(scan_paths([path]))
    ok = all(r["ok"] for r in results)
    if args.json_output:
        totals = {k: sum(r.get("counts", {}).get(k, 0) for r in results) for k in KINDS}
        print(json.dumps({"ok": ok, "counts": totals,
                          "total": sum(totals.values()),
                          "files": results,
                          "findings": [f for r in results for f in r["findings"]]}, indent=2, sort_keys=True))
    else:
        sys.stdout.write(format_results(results))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
