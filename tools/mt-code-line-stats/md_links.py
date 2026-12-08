#!/usr/bin/env python3
"""Offline markdown local-link checker (stdlib only, no network).
Usage: python3 md_links.py [--json] <dir>
Scans .md files under a directory (recursive, sorted, skipping
__pycache__), extracts inline links [text](target), checks local
targets exist relative to the source file. Targets containing
"://", or starting with "#" or "mailto:", are not checked.
Exit 0 all local links ok, 1 broken/missing dir, 2 no argument.
"""
import json
import re
import sys
from pathlib import Path

LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)")


def is_external(target):
    return "://" in target or target.startswith("#") or target.startswith("mailto:")


def extract_links(text):
    links = []
    for i, line in enumerate(text.splitlines(), 1):
        for match in LINK_RE.finditer(line):
            links.append({"line": i, "target": match.group(1)})
    return links


def check_link(source_path, target):
    if is_external(target):
        return True
    local = target.split("#", 1)[0]
    if not local:
        return True
    resolved = Path(source_path).parent / local
    return resolved.exists()


def scan_dir(root):
    root = Path(root)
    paths = sorted(p for p in root.rglob("*.md")
                   if p.is_file() and "__pycache__" not in p.parts)
    links = []
    broken = 0
    for path in paths:
        rel = str(path.relative_to(root))
        text = path.read_text(encoding="utf-8")
        for link in extract_links(text):
            ok = check_link(path, link["target"])
            if not ok:
                broken += 1
            links.append({"file": rel, "line": link["line"],
                          "target": link["target"], "ok": ok})
    links.sort(key=lambda x: (x["file"], x["line"], x["target"]))
    return {"links": links, "totals": {"files": len(paths), "links": len(links), "broken": broken}}


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    json_mode = "--json" in args
    args = [a for a in args if a != "--json"]
    if not args:
        print("usage: md_links.py [--json] <dir>", file=sys.stderr)
        return 2
    root = Path(args[0])
    if not root.is_dir():
        print("error: missing directory %s" % args[0], file=sys.stderr)
        return 1
    result = scan_dir(root)
    if json_mode:
        print(json.dumps(result, sort_keys=True, indent=2))
    else:
        for entry in result["links"]:
            state = "ok" if entry["ok"] else "broken"
            print("%s:%d: %s (%s)" % (entry["file"], entry["line"], entry["target"], state))
        t = result["totals"]
        print("md_links: files=%d links=%d broken=%d" % (t["files"], t["links"], t["broken"]))
    return 0 if result["totals"]["broken"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
