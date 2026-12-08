#!/usr/bin/env python3
"""Offline attribution docs checker (stdlib only, no network).
Usage: python3 attribution_check.py [--json] [--explain] [--only-errors] [--summary] <dir>
Scans *.md/*.txt recursively (sorted).
Checks: non-empty; first non-blank line is '# ' heading for .md; attribution
line containing Unofficial/Made by an AI agent; author/agent credit;
date line; source/example link; TODO placeholder.
Opt-ins (default output unchanged): --explain one line per problem,
--only-errors suppress/filter clean files, --summary final totals line/field.
Exit 0 clean, 1 problems or missing dir, 2 no argument/bad usage.
"""
import json
import re
import sys
from pathlib import Path

EXTS = (".md", ".txt")
DATE_RE = re.compile(r"\b\d{4}-\d{2}-\d{2}\b")
LINK_RE = re.compile(r"https?://|example\.test|\[[^\]]+\]\(")


def check_text(text, suffix=""):
    problems = []
    if not text.strip():
        return {"ok": False, "problems": ["empty: file has no content"]}
    lines = text.splitlines()
    if suffix == ".md":
        first = next((ln for ln in lines if ln.strip()), "")
        if not first.startswith("# "):
            problems.append("title: missing '# ' heading on first non-blank line")
    low = text.lower()
    if "unofficial" not in low and "made by an ai agent" not in low:
        problems.append("attribution: missing attribution line (Unofficial / Made by an AI agent)")
    if "hivepunk" not in low and "ai agent" not in low and "made by" not in low:
        problems.append("attribution: missing author/agent credit")
    if not DATE_RE.search(text):
        problems.append("attribution: missing date (YYYY-MM-DD)")
    if not LINK_RE.search(text):
        problems.append("attribution: missing source link")
    for n, ln in enumerate(lines, 1):
        if "TODO" in ln or "FIXME" in ln or "XXX" in ln:
            problems.append("placeholder: line %d TODO/FIXME marker" % n)
    return {"ok": not problems, "problems": sorted(problems)}


check = check_text


def explain_problem(problem):
    if problem.startswith("attribution:"):
        return "attribution: without clear attribution, date or source, a reader cannot tell who made this, when, or where it came from."
    if problem.startswith("empty:"):
        return "empty: an empty file carries no information for a reader to act on."
    if problem.startswith("title:"):
        return "title: without a heading a reader cannot tell what the document is about at a glance."
    if problem.startswith("placeholder:"):
        return "placeholder: a leftover TODO/FIXME marker signals unfinished work."
    if problem.startswith("file:"):
        return "file: the file could not be read, so its contents could not be checked."
    return "problem: " + problem


def summary_string(totals):
    return "files=%d clean=%d files_with_problems=%d problems=%d" % (totals["files"], totals["clean"], totals["files_with_problems"], totals["problems"])


def scan_dir(root, explain=False, only_errors=False, summary=False):
    root = Path(root)
    paths = sorted(p for p in root.rglob("*") if p.is_file() and p.suffix in EXTS)
    files = []
    total = withp = 0
    for path in paths:
        rel = str(path.relative_to(root))
        try:
            text = path.read_text(encoding="utf-8")
        except Exception as exc:
            entry = {"file": rel, "ok": False, "problems": ["file: unreadable file " + type(exc).__name__]}
        else:
            r = check_text(text, path.suffix)
            entry = {"file": rel, "ok": r["ok"], "problems": r["problems"]}
        if explain:
            entry["explanations"] = [explain_problem(p) for p in entry["problems"]]
        total += len(entry["problems"])
        if entry["problems"]:
            withp += 1
        files.append(entry)
    totals = {"files": len(paths), "files_with_problems": withp, "problems": total, "clean": len(paths) - withp}
    if only_errors:
        files = [e for e in files if not e["ok"]]
    result = {"files": files, "totals": totals}
    if summary:
        result["summary"] = summary_string(totals)
    return result


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    json_mode = "--json" in args
    explain = "--explain" in args
    only_errors = "--only-errors" in args
    summary = "--summary" in args
    args = [a for a in args if a not in ("--json", "--explain", "--only-errors", "--summary")]
    if not args or len(args) > 1 or any(a.startswith("-") for a in args):
        print("usage: attribution_check.py [--json] [--explain] [--only-errors] [--summary] <dir>", file=sys.stderr)
        return 2
    root = Path(args[0])
    if not root.is_dir():
        print("error: missing directory %s" % args[0], file=sys.stderr)
        return 1
    result = scan_dir(root, explain=explain, only_errors=only_errors, summary=summary)
    if json_mode:
        print(json.dumps(result, sort_keys=True, indent=2))
    else:
        for e in result["files"]:
            if only_errors and e["ok"]:
                continue
            if e["ok"]:
                print("%s: ok" % e["file"])
            else:
                print("%s: %s" % (e["file"], "; ".join(e["problems"])))
                if explain:
                    for exp in e.get("explanations", []):
                        print("explain: " + exp)
        t = result["totals"]
        print("attribution_check: " + summary_string(t))
        if summary:
            print("summary: " + summary_string(t))
    return 0 if result["totals"]["problems"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
