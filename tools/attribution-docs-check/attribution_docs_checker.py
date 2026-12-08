#!/usr/bin/env python3
"""Offline checker for attribution/disclosure docs (stdlib only).

Pinned snapshot when aeon is mentioned:
aeonfun/aeon 43516abfa6ed578c3ff40f740b7279f3a0bd7823
Usage: python3 attribution_docs_checker.py [--json] <docs-dir>
Exit 0 no problems, 1 problems/missing dir, 2 no argument. No network.
"""
import json
import sys
from pathlib import Path

PINNED_COMMIT = "43516abfa6ed578c3ff40f740b7279f3a0bd7823"
DISCLOSURE_TOKENS = ("Unofficial", "Made by an AI agent", "Not affiliated")
LABELS = ("FACT", "DERIVED", "UNKNOWN")


def check_doc_text(text, label):
    if text is None:
        text = ""
    if not isinstance(text, str):
        text = str(text)
    text = text.lstrip("\ufeff")
    problems = []
    head = "\n".join(text.splitlines()[:5])
    for token in DISCLOSURE_TOKENS:
        if token not in head:
            problems.append(label + ": missing disclosure " + token)
    for token in LABELS:
        if token not in text:
            problems.append(label + ": missing label " + token)
    if "aeon" in text.lower() and PINNED_COMMIT not in text:
        problems.append(label + ": missing pinned commit " + PINNED_COMMIT)
    return problems


def check_docs(root):
    root = Path(root)
    if not root.is_dir():
        return ["missing directory: " + str(root)]
    docs = sorted(p for p in root.glob("*.md") if p.is_file())
    if not docs:
        return ["no markdown docs found"]
    problems = []
    for p in docs:
        try:
            text = p.read_text(encoding="utf-8-sig")
        except (OSError, UnicodeDecodeError) as exc:
            problems.append(p.name + ": unreadable file " + type(exc).__name__)
            continue
        problems.extend(check_doc_text(text, p.name))
    return sorted(problems)


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    json_mode = "--json" in args
    args = [a for a in args if a != "--json"]
    if not args:
        print("usage: attribution_docs_checker.py [--json] <docs-dir>", file=sys.stderr)
        return 2
    root = Path(args[0])
    if not root.is_dir():
        print("error: missing directory %s" % args[0], file=sys.stderr)
        return 1
    problems = check_docs(root)
    if json_mode:
        print(json.dumps({"ok": not problems, "problems": problems}, sort_keys=True, indent=2))
    else:
        for p in problems:
            print("PROBLEM " + p)
        print("attribution_docs_checker: %d problem(s)" % len(problems))
    return 0 if not problems else 1


if __name__ == "__main__":
    raise SystemExit(main())
