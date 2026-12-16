#!/usr/bin/env python3
"""Offline bracket balance checker, stdlib-only. Inputs are data only.

Checks (), [] and {} balance, ignoring brackets inside
single/double-quoted strings (backslash escapes honoured) and
after '#' to end of line. An escaped quote inside a string
keeps that string open for the rest of the line, so brackets
after an escaped quote are ignored as string content.
Exit: 0 balanced, 1 unbalanced, 2 usage / unreadable input.
"""
import json, sys
from pathlib import Path
__all__ = ["check_text", "check_bytes", "check_file", "parse_brackets", "validate", "check", "main"]
_PAIRS = {"(": ")", "[": "]", "{": "}"}
_CLOSERS = {v: k for k, v in _PAIRS.items()}

def parse_brackets(text, filename=""):
    if isinstance(text, bytes):
        try:
            text = text.decode("utf-8")
        except UnicodeDecodeError as exc:
            return {"ok": False, "problems": ["not valid UTF-8: %s" % exc], "warnings": [], "pairs": 0, "max_depth": 0, "file": filename, "stats": {}}
    text = str(text)
    problems = []
    stack = []  # (char, lineno)
    pairs = 0
    max_depth = 0
    stats = {"()": 0, "[]": 0, "{}": 0}
    for lineno, line in enumerate(text.splitlines(), 1):
        quote = None
        escaped = False
        escaped_quote_seen = False
        i = 0
        while i < len(line):
            ch = line[i]
            if quote:
                if escaped_quote_seen:
                    i += 1
                    continue
                if escaped:
                    escaped = False
                    if ch == quote:
                        escaped_quote_seen = True
                elif ch == "\\":
                    escaped = True
                elif ch == quote:
                    quote = None
                i += 1
                continue
            if ch == "#":
                break
            if ch in ("\"", "'"):
                quote = ch
                i += 1
                continue
            if ch in _PAIRS:
                stack.append((ch, lineno))
                max_depth = max(max_depth, len(stack))
            elif ch in _CLOSERS:
                if not stack:
                    problems.append("line %d: unmatched closer %r" % (lineno, ch))
                else:
                    opener, oline = stack.pop()
                    if _PAIRS[opener] != ch:
                        problems.append("line %d: mismatched closer %r for %r opened line %d" % (lineno, ch, opener, oline))
                    else:
                        pairs += 1
                        stats[opener + ch] += 1
            i += 1
    for opener, oline in stack:
        problems.append("line %d: unclosed %r" % (oline, opener))
    return {"ok": not problems, "problems": problems, "warnings": [], "pairs": pairs, "count": pairs, "max_depth": max_depth, "depth": max_depth, "file": filename, "stats": stats, "unclosed": len(stack)}

def check_text(text, filename=""):
    return parse_brackets(text, filename=filename)

def check_bytes(data, filename=""):
    return parse_brackets(data, filename=filename)

def check_file(path):
    p = Path(path)
    try:
        data = p.read_bytes()
    except OSError as exc:
        return {"ok": False, "problems": ["unreadable input: %s" % exc], "warnings": [], "pairs": 0, "count": 0, "max_depth": 0, "depth": 0, "file": str(path), "stats": {}, "unclosed": 0}
    rep = parse_brackets(data, filename=str(path))
    return rep

validate = check_text
check = check_text

def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    fmt, pos = "text", []
    i = 0
    while i < len(argv):
        a = argv[i]
        if a in ("-h", "--help"):
            print("usage: bracket_balance.py [--format text|json] FILE..."); return 0
        elif a == "--format":
            i += 1; fmt = argv[i] if i < len(argv) else ""
        elif a.startswith("--format="): fmt = a.split("=", 1)[1]
        elif a.startswith("-"): print("unknown option: %s" % a, file=sys.stderr); return 2
        else: pos.append(a)
        i += 1
    if fmt not in ("text", "json") or not pos:
        print("usage: bracket_balance.py [--format text|json] FILE...", file=sys.stderr); return 2
    reports = []
    for p in pos:
        if not Path(p).is_file():
            print("unreadable input: %s" % p, file=sys.stderr); return 2
        reports.append(check_file(p))
    ok = all(r["ok"] for r in reports)
    if fmt == "json":
        print(json.dumps({"ok": ok, "files": reports}, indent=2))
    else:
        for r in reports:
            if r["ok"]:
                print("ok %s (%d pairs)" % (r["file"], r["pairs"]))
            else:
                for p in r["problems"]: print("PROBLEM %s: %s" % (r["file"], p), file=sys.stderr)
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main())
