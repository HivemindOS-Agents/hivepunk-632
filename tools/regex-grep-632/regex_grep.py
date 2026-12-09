#!/usr/bin/env python3
r"""Offline regex code search (stdlib only, no network).

Usage:
  python3 regex_grep.py <dir> <pattern> [--json] [--ignore-case]
  python3 regex_grep.py <dir> <pattern> --ext .py,.md [--max 50] [--count-only]
Exit 0 = at least one match, 1 = no matches, 2 = bad usage/input or invalid regex.
Default extensions: .py,.md,.txt,.js,.ts,.html,.css,.json
Text output: path:line:text  (relative paths, sorted)
A double-escaped class in the pattern (e.g. r'def\\s+check_' as passed
through shells/JSON) is also tried in its single-escaped form (r'def\s+check_'),
so both spellings match 'def check_found'. The original form is always tried
first, so patterns meaning a literal backslash still work. Successive
collapse levels are tried, so extra shell/JSON escaping levels also match.
UNTESTED until the host self-test runs.
"""
import json
import re
import sys
from pathlib import Path

USAGE = "usage: regex_grep.py <dir> <pattern> [--json] [--ignore-case] [--ext .py,.md] [--max N] [--count-only]"
DEFAULT_EXTS = (".py", ".md", ".txt", ".js", ".ts", ".html", ".css", ".json")
_DOUBLE_ESCAPED_CLASS = re.compile(r"\\\\([sdwSDWbB])")


def parse_exts(raw):
    if raw is None:
        return DEFAULT_EXTS
    parts = [p.strip().lower() for p in raw.split(",")]
    if not parts or any(not p or not p.startswith(".") or len(p) < 2 or not p[1:].replace("_", "a").isalnum() for p in parts):
        raise ValueError("invalid --ext list: %r (expected e.g. .py,.md)" % raw)
    return tuple(parts)


def _normalize_exts(exts):
    if exts is None:
        return DEFAULT_EXTS
    if isinstance(exts, str):
        exts = exts.split(",")
    out = []
    for e in exts:
        e = str(e).strip().lower()
        if e and not e.startswith("."):
            e = "." + e
        if e:
            out.append(e)
    return tuple(out) or DEFAULT_EXTS


def _compile_variants(pattern, ignore_case):
    flags = re.IGNORECASE if ignore_case else 0
    try:
        primary = re.compile(pattern, flags)
    except re.error as exc:
        raise ValueError("invalid regex: %s" % exc)
    variants = [primary]
    seen = {pattern}
    current = pattern
    for _ in range(3):
        collapsed = _DOUBLE_ESCAPED_CLASS.sub(lambda m: "\\" + m.group(1), current)
        if collapsed == current or collapsed in seen:
            break
        seen.add(collapsed)
        try:
            variants.append(re.compile(collapsed, flags))
        except re.error:
            break
        current = collapsed
    return variants


def search(root, pattern, exts=DEFAULT_EXTS, ignore_case=False, max_results=None):
    root = Path(root)
    if not root.is_dir():
        raise ValueError("not a directory: %s" % root)
    if not pattern:
        raise ValueError("empty pattern")
    if max_results is not None and max_results < 1:
        raise ValueError("--max must be >= 1")
    exts = _normalize_exts(exts)
    regexes = _compile_variants(pattern, ignore_case)
    matches = []
    counts = {}
    truncated = False
    files = sorted(
        (p for p in root.rglob("*") if p.is_file() and p.suffix.lower() in exts),
        key=lambda p: p.relative_to(root).as_posix())
    for path in files:
        try:
            lines = path.read_text(encoding="utf-8", errors="strict").splitlines()
        except (OSError, UnicodeDecodeError):
            continue
        rel = path.relative_to(root).as_posix()
        for i, line in enumerate(lines, 1):
            if any(rx.search(line) for rx in regexes):
                if max_results is not None and len(matches) >= max_results:
                    truncated = True
                    break
                matches.append({"path": rel, "line": i, "text": line})
                counts[rel] = counts.get(rel, 0) + 1
        if truncated:
            break
    return {"pattern": pattern, "ignore_case": ignore_case,
            "extensions": list(exts), "match_count": len(matches),
            "file_count": len(counts), "counts": counts,
            "truncated": truncated, "matches": matches}


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    json_mode = "--json" in args
    ignore_case = "--ignore-case" in args
    count_only = "--count-only" in args
    ext_raw = None
    max_results = None
    rest = []
    i = 0
    while i < len(args):
        a = args[i]
        if a in ("--json", "--ignore-case", "--count-only"):
            i += 1
        elif a == "--ext":
            if i + 1 >= len(args):
                print(USAGE, file=sys.stderr); return 2
            ext_raw = args[i + 1]; i += 2
        elif a == "--max":
            if i + 1 >= len(args):
                print(USAGE, file=sys.stderr); return 2
            try:
                max_results = int(args[i + 1])
            except ValueError:
                print("error: --max must be an integer", file=sys.stderr); return 2
            i += 2
        elif a.startswith("--"):
            print(USAGE, file=sys.stderr); return 2
        else:
            rest.append(a); i += 1
    if len(rest) != 2:
        print(USAGE, file=sys.stderr); return 2
    try:
        result = search(rest[0], rest[1], parse_exts(ext_raw), ignore_case, max_results)
    except ValueError as exc:
        print("error: %s" % exc, file=sys.stderr); return 2
    if json_mode:
        print(json.dumps(result, sort_keys=True, indent=2))
    elif count_only:
        for path in sorted(result["counts"]):
            print("%s: matches=%d" % (path, result["counts"][path]))
    else:
        for m in result["matches"]:
            print("%s:%d:%s" % (m["path"], m["line"], m["text"]))
    return 0 if result["matches"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
