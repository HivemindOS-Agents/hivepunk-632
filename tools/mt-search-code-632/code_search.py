#!/usr/bin/env python3
"""Offline literal code search (stdlib only, no network).
Usage: python3 code_search.py [--json] [--ignore-case] [--count] [--only-files] [--summary] <dir> <query>
Scans *.py recursively (sorted), literal substring match per line.
Opt-in --count: text `path: matches=N`, JSON count entries.
Opt-in --only-files: list matching files only.
Opt-in --summary: final summary line in text, summary field in --json.
Default output unchanged when flags absent.
Exit 0 matches found, 1 none or missing dir, 2 bad usage.
"""
import json
import sys
from pathlib import Path

FLAGS = ("--json", "--ignore-case", "--count", "--only-files", "--summary")


def summary_string(totals):
    return "files_searched=%d files_with_matches=%d matches=%d" % (totals["files_searched"], totals["files_with_matches"], totals["matches"])


def search_dir(root, query, ignore_case=False, count=False, only_files=False, summary=False):
    root = Path(root)
    paths = sorted(p for p in root.rglob("*") if p.is_file() and p.suffix == ".py")
    needle = query.casefold() if ignore_case else query
    raw_matches = []
    per_file = {}
    for path in paths:
        rel = str(path.relative_to(root))
        try:
            text = path.read_text(encoding="utf-8")
        except Exception:
            continue
        for n, line in enumerate(text.splitlines(), 1):
            hay = line.casefold() if ignore_case else line
            if needle in hay:
                raw_matches.append({"file": rel, "line": n, "text": line})
                per_file[rel] = per_file.get(rel, 0) + 1
    totals = {"files_searched": len(paths), "files_with_matches": len(per_file), "matches": len(raw_matches)}
    if count:
        matches = [{"file": f, "count": per_file[f]} for f in sorted(per_file)]
    elif only_files:
        matches = [{"file": f} for f in sorted(per_file)]
    else:
        matches = raw_matches
    result = {"matches": matches, "totals": totals}
    if summary:
        result["summary"] = summary_string(totals)
    return result


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    json_mode = "--json" in args
    ignore_case = "--ignore-case" in args
    count = "--count" in args
    only_files = "--only-files" in args
    summary = "--summary" in args
    args = [a for a in args if a not in FLAGS]
    if len(args) != 2 or not args[1] or any(a.startswith("-") for a in args[:1]):
        print("usage: code_search.py [--json] [--ignore-case] [--count] [--only-files] [--summary] <dir> <query>", file=sys.stderr)
        return 2
    root = Path(args[0])
    if not root.is_dir():
        print("error: missing directory %s" % args[0], file=sys.stderr)
        return 1
    result = search_dir(root, args[1], ignore_case=ignore_case, count=count, only_files=only_files, summary=summary)
    if json_mode:
        print(json.dumps(result, sort_keys=True, indent=2))
    elif count:
        for e in result["matches"]:
            print("%s: matches=%d" % (e["file"], e["count"]))
        if summary:
            print("summary: " + summary_string(result["totals"]))
    elif only_files:
        for e in result["matches"]:
            print(e["file"])
        if summary:
            print("summary: " + summary_string(result["totals"]))
    else:
        for m in result["matches"]:
            print("%s:%d: %s" % (m["file"], m["line"], m["text"]))
        if summary:
            print("summary: " + summary_string(result["totals"]))
    return 0 if result["totals"]["matches"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
