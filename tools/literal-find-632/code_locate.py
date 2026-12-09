#!/usr/bin/env python3
"""Offline literal code finder (stdlib only, no network).

Usage:
  python3 code_locate.py <dir> <query> [--json] [--ignore-case]
  python3 code_locate.py <dir> <query> --ext .py,.md [--count] [--only-files]
Exit 0 = at least one match, 1 = no matches, 2 = bad usage/input.
Default extensions: .py,.md,.txt  (text default: path:line:text)
UNTESTED until the host self-test runs.
"""
import json
import sys
from pathlib import Path

USAGE = "usage: code_locate.py <dir> <query> [--json] [--ignore-case] [--ext .py,.md] [--count] [--only-files]"
DEFAULT_EXTS = (".py", ".md", ".txt")


def parse_exts(raw):
    if raw is None:
        return DEFAULT_EXTS
    parts = [p.strip().lower() for p in raw.split(",")]
    if not parts or any(not p or not p.startswith(".") or len(p) < 2 or not p[1:].replace("_", "a").isalnum() for p in parts):
        raise ValueError("invalid --ext list: %r (expected e.g. .py,.md)" % raw)
    return tuple(parts)


def find(root, query, exts=DEFAULT_EXTS, ignore_case=False):
    root = Path(root)
    if not root.is_dir():
        raise ValueError("not a directory: %s" % root)
    if not query:
        raise ValueError("empty query")
    needle = query.casefold() if ignore_case else query
    matches = []
    counts = {}
    scanned = 0
    files = sorted((p for p in root.rglob("*") if p.is_file() and p.suffix.lower() in exts), key=lambda p: p.relative_to(root).as_posix())
    for path in files:
        scanned += 1
        try:
            lines = path.read_text(encoding="utf-8", errors="strict").splitlines()
        except (OSError, UnicodeDecodeError):
            continue
        rel = path.relative_to(root).as_posix()
        n = 0
        for i, line in enumerate(lines, 1):
            hay = line.casefold() if ignore_case else line
            if needle in hay:
                matches.append({"path": rel, "line": i, "text": line})
                n += 1
        if n:
            counts[rel] = n
    return {"query": query, "ignore_case": ignore_case, "extensions": list(exts), "files_scanned": scanned, "match_count": len(matches), "file_count": len(counts), "counts": counts, "matches": matches}


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    json_mode = "--json" in args
    ignore_case = "--ignore-case" in args
    count_mode = "--count" in args
    only_files = "--only-files" in args
    ext_raw = None
    rest = []
    i = 0
    while i < len(args):
        a = args[i]
        if a in ("--json", "--ignore-case", "--count", "--only-files"):
            i += 1
        elif a == "--ext":
            if i + 1 >= len(args):
                print(USAGE, file=sys.stderr); return 2
            ext_raw = args[i + 1]; i += 2
        elif a.startswith("--"):
            print(USAGE, file=sys.stderr); return 2
        else:
            rest.append(a); i += 1
    if len(rest) != 2:
        print(USAGE, file=sys.stderr); return 2
    try:
        exts = parse_exts(ext_raw)
        result = find(rest[0], rest[1], exts, ignore_case)
    except ValueError as exc:
        print("error: %s" % exc, file=sys.stderr); return 2
    if json_mode:
        print(json.dumps(result, sort_keys=True, indent=2))
    elif only_files:
        for path in sorted(result["counts"]):
            print(path)
    elif count_mode:
        for path in sorted(result["counts"]):
            print("%s: matches=%d" % (path, result["counts"][path]))
    else:
        for m in result["matches"]:
            print("%s:%d:%s" % (m["path"], m["line"], m["text"]))
    return 0 if result["matches"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
