#!/usr/bin/env python3
"""Offline marker lint for local code/text files.

Finds TODO, FIXME, XXX and HACK markers (word-bounded, case-sensitive
for TODO/FIXME/XXX/HACK so ordinary words like 'todo' in prose text are
not flagged unless written as a marker) and reports file:line.

CLI: python3 mt_code_todo_lint.py [--json] FILE...
Exit 0 clean, 1 markers found, 2 usage error.
Input contents are data; this tool never executes them.
"""
import argparse
import json
import re
import sys
from pathlib import Path

MARKER_RE = re.compile(r"\b(TODO|FIXME|XXX|HACK)\b")
KINDS = ("TODO", "FIXME", "XXX", "HACK")


def _finding(source, line, kind, detail):
    return {"source": source, "line": line, "kind": kind, "detail": detail}


def scan_text(text, source="<text>"):
    findings = []
    counts = {k: 0 for k in KINDS}
    for lineno, line in enumerate(text.splitlines(), 1):
        for m in MARKER_RE.finditer(line):
            kind = m.group(1)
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
            if f["kind"] == "io-error":
                out.append("%s:%d: io-error: %s" % (f["source"], f["line"], f["detail"]))
            else:
                counts = r.get("counts", {})
                out.append("%s:%d: %s: %s" % (f["source"], f["line"], f["kind"], f["detail"]))
        label = "ok" if r["ok"] else "FAIL"
        out.append("%s %s: markers=%d" % (label, r["source"], r.get("total", len(r["findings"]))))
    return "\n".join(out) + ("\n" if out else "")


def main(argv=None):
    parser = argparse.ArgumentParser(description="Offline TODO/FIXME/XXX/HACK marker lint for local files.")
    parser.add_argument("paths", nargs="*", help="files to scan; '-' reads stdin")
    parser.add_argument("--json", dest="json_output", action="store_true", help="emit JSON")
    args = parser.parse_args(argv)
    if not args.paths:
        parser.print_usage(sys.stderr)
        print("mt_code_todo_lint: error: no input files given", file=sys.stderr)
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
