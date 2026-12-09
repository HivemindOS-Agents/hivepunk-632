#!/usr/bin/env python3
"""Offline code word-frequency counter (stdlib only, no network).

Usage:
  python3 wordfreq.py <dir> [--json] [--ignore-case]
  python3 wordfreq.py <dir> --ext .py,.md [--min 2] [--top 20]
Exit 0 = at least one token (after filters), 1 = no tokens,
2 = bad usage/input. Tokens: [A-Za-z_][A-Za-z0-9_]*
Text output: count<TAB>word, sorted count desc then word asc.
UNTESTED until the host self-test runs.
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

USAGE = "usage: wordfreq.py <dir> [--json] [--ignore-case] [--ext .py,.md] [--min N] [--top N]"
DEFAULT_EXTS = (".py", ".md", ".txt", ".js", ".ts", ".html", ".css", ".json")
TOKEN = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")


def parse_exts(raw):
    if raw is None:
        return DEFAULT_EXTS
    parts = [p.strip().lower() for p in raw.split(",")]
    if not parts or any(not p or not p.startswith(".") or len(p) < 2 or not p[1:].replace("_", "a").isalnum() for p in parts):
        raise ValueError("invalid --ext list: %r (expected e.g. .py,.md)" % raw)
    return tuple(parts)


def count_tokens(root, exts=DEFAULT_EXTS, ignore_case=False, min_count=1, top=None):
    root = Path(root)
    if not root.is_dir():
        raise ValueError("not a directory: %s" % root)
    if min_count < 1:
        raise ValueError("--min must be >= 1")
    if top is not None and top < 1:
        raise ValueError("--top must be >= 1")
    counts = Counter()
    files_scanned = 0
    total = 0
    files = sorted((p for p in root.rglob("*") if p.is_file() and p.suffix.lower() in exts), key=lambda p: p.relative_to(root).as_posix())
    for path in files:
        files_scanned += 1
        try:
            text = path.read_text(encoding="utf-8", errors="strict")
        except (OSError, UnicodeDecodeError):
            continue
        for tok in TOKEN.findall(text):
            counts[tok.lower() if ignore_case else tok] += 1
            total += 1
    ordered = sorted(((w, c) for w, c in counts.items() if c >= min_count), key=lambda wc: (-wc[1], wc[0]))
    if top is not None:
        ordered = ordered[:top]
    return {"extensions": list(exts), "ignore_case": ignore_case, "files_scanned": files_scanned, "token_count": total, "distinct": len(counts), "min": min_count, "top": top, "frequencies": [[w, c] for w, c in ordered], "counts": {w: c for w, c in ordered}}


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    json_mode = "--json" in args
    ignore_case = "--ignore-case" in args
    ext_raw = None
    min_count = 1
    top = None
    rest = []
    i = 0
    while i < len(args):
        a = args[i]
        if a in ("--json", "--ignore-case"):
            i += 1
        elif a in ("--ext", "--min", "--top"):
            if i + 1 >= len(args):
                print(USAGE, file=sys.stderr); return 2
            val = args[i + 1]
            if a == "--ext":
                ext_raw = val
            else:
                try:
                    num = int(val)
                except ValueError:
                    print("error: %s must be an integer" % a, file=sys.stderr); return 2
                if a == "--min":
                    min_count = num
                else:
                    top = num
            i += 2
        elif a.startswith("--"):
            print(USAGE, file=sys.stderr); return 2
        else:
            rest.append(a); i += 1
    if len(rest) != 1:
        print(USAGE, file=sys.stderr); return 2
    try:
        result = count_tokens(rest[0], parse_exts(ext_raw), ignore_case, min_count, top)
    except ValueError as exc:
        print("error: %s" % exc, file=sys.stderr); return 2
    if json_mode:
        print(json.dumps(result, sort_keys=True, indent=2))
    else:
        for word, count in result["frequencies"]:
            print("%d\t%s" % (count, word))
    return 0 if result["frequencies"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
