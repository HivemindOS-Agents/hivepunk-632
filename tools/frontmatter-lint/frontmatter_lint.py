#!/usr/bin/env python3
"""Detect unclosed YAML frontmatter blocks in Markdown files.

A file has frontmatter only when its first line is exactly '---'
(after optional BOM / trailing whitespace). It is closed only by a
later line that is exactly '---' or '...' . Otherwise it is unclosed.
"""
import sys
from pathlib import Path

CLOSERS = {"---", "..."}

def _norm(line):
    return line.rstrip("\r\n").rstrip(" \t")

def check_text(text):
    """Return list of (line, message) issues for text. Empty = ok."""
    if text.startswith("\ufeff"):
        text = text[1:]
    lines = text.splitlines()
    if not lines:
        return []
    if _norm(lines[0]) != "---":
        return []
    for line in lines[1:]:
        if _norm(line) in CLOSERS:
            return []
    return [(1, "frontmatter is not closed (missing closing ---)")]

def check_file(path):
    text = Path(path).read_text(encoding="utf-8", errors="strict")
    return check_text(text)

def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or "-h" in argv or "--help" in argv:
        print("Usage: python3 frontmatter_lint.py FILE.md [FILE2.md ...]")
        print("Exit 0: all checked files ok. Exit 1: unclosed frontmatter found. Exit 2: usage/read error.")
        return 0 if argv else 2
    status = 0
    for name in argv:
        try:
            issues = check_file(name)
        except (OSError, UnicodeDecodeError) as exc:
            print(f"{name}: error: {exc}", file=sys.stderr)
            status = 2
            continue
        for lineno, msg in issues:
            print(f"{name}:{lineno}:1: [error] {msg}")
            if status == 0:
                status = 1
    return status

if __name__ == "__main__":
    raise SystemExit(main())
