#!/usr/bin/env python3
"""Offline literal code search (stdlib only, no network).
Usage: python3 code_search.py [--json] [--ignore-case] [--count] [--only-files] [--summary] [--context N] [--max-results N] [--ext LIST] <dir> <query>
Scans *.py recursively (sorted), literal substring match per line.
Opt-in --count: text `path: matches=N`, JSON count entries.
Opt-in --only-files: list matching files only.
Opt-in --summary: final summary line in text, summary field in --json.
Opt-in --context N: text prints N lines before/after each match; JSON adds context list per match.
Opt-in --max-results N: limit printed matches/entries to first N; JSON adds truncated flag.
Opt-in --ext LIST: comma-separated extensions (e.g. .py,.md) filter scanned files; default *.py only.
Default output unchanged when flags absent.
Exit 0 matches found, 1 none or missing dir, 2 bad usage.
"""
import json
import sys
from pathlib import Path

FLAGS = ("--json", "--ignore-case", "--count", "--only-files", "--summary")
USAGE = "usage: code_search.py [--json] [--ignore-case] [--count] [--only-files] [--summary] [--context N] [--max-results N] [--ext LIST] <dir> <query>"


def summary_string(totals):
    return "files_searched=%d files_with_matches=%d matches=%d" % (totals["files_searched"], totals["files_with_matches"], totals["matches"])


def _valid_ext_list(raw):
    if not raw:
        return None
    parts = raw.split(",")
    for part in parts:
        if len(part) < 2 or not part.startswith(".") or any(ch.isspace() or ch in "/\\" for ch in part):
            return None
    return parts


def _parse_opts(args):
    context = 0
    max_results = None
    ext = None
    rest = []
    i = 0
    while i < len(args):
        a = args[i]
        if a in ("--context", "--max-results", "--ext"):
            if i + 1 >= len(args):
                return None, None, None, None
            raw = args[i + 1]
            if a == "--ext":
                ext = _valid_ext_list(raw)
                if ext is None:
                    return None, None, None, None
            else:
                try:
                    value = int(raw)
                except ValueError:
                    return None, None, None, None
                if value < 0:
                    return None, None, None, None
                if a == "--context":
                    context = value
                else:
                    max_results = value
            i += 2
        elif a.startswith("--ext="):
            ext = _valid_ext_list(a[len("--ext="):])
            if ext is None:
                return None, None, None, None
            i += 1
        else:
            rest.append(a)
            i += 1
    return context, max_results, ext, rest


def search_dir(root, query, ignore_case=False, count=False, only_files=False, summary=False, context=0, max_results=None, ext=None):
    root = Path(root)
    wanted = set(ext) if ext is not None else {".py"}
    paths = sorted(p for p in root.rglob("*") if p.is_file() and p.suffix in wanted)
    needle = query.casefold() if ignore_case else query
    raw_matches = []
    per_file = {}
    for path in paths:
        rel = str(path.relative_to(root))
        try:
            text = path.read_text(encoding="utf-8")
        except Exception:
            continue
        lines = text.splitlines()
        for n, line in enumerate(lines, 1):
            hay = line.casefold() if ignore_case else line
            if needle in hay:
                entry = {"file": rel, "line": n, "text": line}
                if context:
                    lo = max(1, n - context)
                    hi = min(len(lines), n + context)
                    entry["context"] = [{"line": j, "text": lines[j - 1]} for j in range(lo, hi + 1)]
                raw_matches.append(entry)
                per_file[rel] = per_file.get(rel, 0) + 1
    totals = {"files_searched": len(paths), "files_with_matches": len(per_file), "matches": len(raw_matches)}
    if count:
        full = [{"file": f, "count": per_file[f]} for f in sorted(per_file)]
    elif only_files:
        full = [{"file": f} for f in sorted(per_file)]
    else:
        full = raw_matches
    truncated = False
    matches = full
    if max_results is not None:
        truncated = len(full) > max_results
        matches = full[:max_results]
    result = {"matches": matches, "totals": totals}
    if summary:
        result["summary"] = summary_string(totals)
    if max_results is not None:
        result["truncated"] = truncated
    if ext is not None:
        result["ext"] = list(ext)
    return result


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    json_mode = "--json" in args
    ignore_case = "--ignore-case" in args
    count = "--count" in args
    only_files = "--only-files" in args
    summary = "--summary" in args
    context, max_results, ext, args = _parse_opts(args)
    if context is None:
        print(USAGE, file=sys.stderr)
        return 2
    args = [a for a in args if a not in FLAGS]
    if len(args) != 2 or not args[1] or any(a.startswith("-") for a in args[:1]):
        print(USAGE, file=sys.stderr)
        return 2
    root = Path(args[0])
    if not root.is_dir():
        print("error: missing directory %s" % args[0], file=sys.stderr)
        return 1
    result = search_dir(root, args[1], ignore_case=ignore_case, count=count, only_files=only_files, summary=summary, context=context, max_results=max_results, ext=ext)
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
    elif context:
        for m in result["matches"]:
            for c in m["context"]:
                print("%s:%d: %s" % (m["file"], c["line"], c["text"]))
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
