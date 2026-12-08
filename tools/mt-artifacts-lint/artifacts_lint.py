#!/usr/bin/env python3
"""Offline ARTIFACTS.md linter (stdlib only, no network).
Usage: python3 artifacts_lint.py [--json] [ARTIFACTS.md | dir]
With no argument, scans ./ARTIFACTS.md. With a directory argument,
scans <dir>/ARTIFACTS.md. With a file argument, scans that file.
Reports: duplicate http(s) URLs, list entries missing an http(s)
URL, and empty sections (heading with no list entries).
Exit 0 clean, 1 problems or missing file, 2 bad usage.
"""
import json
import re
import sys
from pathlib import Path

URL_RE = re.compile(r"https?://[^\s)\]>\"'<>]+")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.*\S)\s*$")
ENTRY_RE = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+(.*\S)\s*$")
TRAILING = ".,;:"


def extract_urls(text):
    urls = []
    for m in URL_RE.finditer(text or ""):
        urls.append(m.group(0).rstrip(TRAILING))
    return urls


def parse_artifacts(text):
    if text is None:
        text = ""
    if not isinstance(text, str):
        text = str(text)
    text = text.lstrip("\ufeff")
    sections = []
    entries = []
    current = None
    for lineno, line in enumerate(text.splitlines(), 1):
        heading = HEADING_RE.match(line)
        if heading:
            current = heading.group(2).strip()
            sections.append({"section": current, "line": lineno, "entries": 0})
            continue
        entry = ENTRY_RE.match(line)
        if entry:
            body = entry.group(1).strip()
            urls = extract_urls(body)
            entries.append({"section": current if current is not None else "",
                            "line": lineno, "text": body,
                            "url": urls[0] if urls else None,
                            "urls": urls})
            if current is not None:
                for s in sections:
                    if s["section"] == current and s["line"] <= lineno:
                        s["entries"] += 1
    return {"sections": sections, "entries": entries}


def lint_text(text):
    parsed = parse_artifacts(text)
    counts = {}
    for entry in parsed["entries"]:
        for url in entry["urls"]:
            counts[url] = counts.get(url, 0) + 1
    duplicate_urls = sorted(u for u, c in counts.items() if c > 1)
    missing = sorted(
        {"line": e["line"], "section": e["section"], "text": e["text"]}
        for e in parsed["entries"] if not e["urls"]
    )
    # Stable sort for missing entries: by line then text.
    missing.sort(key=lambda x: (x["line"], x["text"]))
    empty_sections = sorted(
        {"section": s["section"], "line": s["line"]}
        for s in parsed["sections"] if s["entries"] == 0
    )
    empty_sections.sort(key=lambda x: (x["line"], x["section"]))
    dup_detail = sorted(
        {"url": u, "count": counts[u]} for u in duplicate_urls
    )
    return {
        "duplicate_urls": dup_detail,
        "entries_missing_url": missing,
        "empty_sections": empty_sections,
        "totals": {
            "entries": len(parsed["entries"]),
            "sections": len(parsed["sections"]),
            "duplicate_urls": len(duplicate_urls),
            "entries_missing_url": len(missing),
            "empty_sections": len(empty_sections),
        },
    }


def scan_file(path):
    path = Path(path)
    if path.is_dir():
        path = path / "ARTIFACTS.md"
    if not path.is_file():
        print("error: missing file %s" % path, file=sys.stderr)
        return None, 1
    try:
        text = path.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError) as exc:
        print("error: unreadable file %s %s" % (path, type(exc).__name__), file=sys.stderr)
        return None, 1
    result = lint_text(text)
    result["file"] = str(path)
    return result, (0 if not (result["duplicate_urls"] or result["entries_missing_url"] or result["empty_sections"]) else 1)


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    json_mode = "--json" in args
    args = [a for a in args if a != "--json"]
    if any(a.startswith("-") for a in args):
        print("usage: artifacts_lint.py [--json] [ARTIFACTS.md | dir]", file=sys.stderr)
        return 2
    if len(args) > 1:
        print("usage: artifacts_lint.py [--json] [ARTIFACTS.md | dir]", file=sys.stderr)
        return 2
    target = args[0] if args else "ARTIFACTS.md"
    result, code = scan_file(target)
    if result is None:
        return code
    if json_mode:
        print(json.dumps(result, sort_keys=True, indent=2))
    else:
        for d in result["duplicate_urls"]:
            print("duplicate_url: %s x%d" % (d["url"], d["count"]))
        for e in result["entries_missing_url"]:
            print("missing_url: line %d [%s] %s" % (e["line"], e["section"], e["text"]))
        for s in result["empty_sections"]:
            print("empty_section: line %d %s" % (s["line"], s["section"]))
        t = result["totals"]
        print("artifacts_lint: sections=%d entries=%d duplicate_urls=%d entries_missing_url=%d empty_sections=%d" % (t["sections"], t["entries"], t["duplicate_urls"], t["entries_missing_url"], t["empty_sections"]))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
