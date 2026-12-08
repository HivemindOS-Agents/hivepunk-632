#!/usr/bin/env python3
"""Offline opportunity-note checker (stdlib only, no network).
Usage: python3 opp_check.py [--json] [--explain] [--only-errors] <dir>
Scans *.md/*.txt recursively (sorted).
Checks: non-empty file; first non-blank line is a '# ' heading (for .md);
cron: lines have 5 valid cron fields; no duplicate non-blank lines.
--explain (opt-in): one-line explanation per reported problem; default output unchanged.
--only-errors (opt-in): suppress clean-file lines in text mode and filter clean
files in --json mode; totals still describe all scanned files; default unchanged.
Exit 0 clean, 1 problems or missing dir, 2 no argument/bad usage.
"""
import json
import sys
from pathlib import Path

EXTS = (".md", ".txt")
CRON_RANGES = [(0, 59), (0, 23), (1, 31), (1, 12), (0, 7)]
CRON_NAMES = ("minute", "hour", "day-of-month", "month", "day-of-week")


def _cron_field_ok(field, lo, hi):
    if field == "*":
        return True
    for part in field.split(","):
        if not part:
            return False
        base = part
        if "/" in part:
            base, _, step = part.partition("/")
            if not step.isdigit() or int(step) < 1:
                return False
        if base == "*":
            continue
        if "-" in base:
            a, _, b = base.partition("-")
            if not (a.isdigit() and b.isdigit()):
                return False
            if not (lo <= int(a) <= hi and lo <= int(b) <= hi and int(a) <= int(b)):
                return False
        else:
            if not base.isdigit() or not (lo <= int(base) <= hi):
                return False
    return True


def cron_problem(line):
    fields = line.split(":", 1)[1].split()
    if len(fields) != 5:
        return "cron: expected 5 fields, got %d" % len(fields)
    bad = [CRON_NAMES[i] for i, f in enumerate(fields) if not _cron_field_ok(f, *CRON_RANGES[i])]
    if bad:
        return "cron: invalid %s field(s)" % ", ".join(bad)
    return None


def check_text(text, suffix=""):
    problems = []
    if not text.strip():
        return {"ok": False, "problems": ["empty: file has no content"]}
    lines = text.splitlines()
    if suffix == ".md":
        first = next((ln for ln in lines if ln.strip()), "")
        if not first.startswith("# "):
            problems.append("title: missing '# ' heading on first non-blank line")
    seen = set()
    dup = []
    for ln in lines:
        s = ln.strip()
        if s.startswith("cron:"):
            p = cron_problem(s)
            if p:
                problems.append(p)
        if s and s in seen and s not in dup:
            dup.append(s)
        if s:
            seen.add(s)
    problems.extend("duplicate-line: '%s'" % d[:40] for d in sorted(dup))
    return {"ok": not problems, "problems": sorted(problems)}


check = check_text


def explain_problem(problem):
    if problem.startswith("cron:"):
        return "cron: a scheduled job with an invalid cron field may never run or run at the wrong time."
    if problem.startswith("empty:"):
        return "empty: an empty file carries no information for a reader to act on."
    if problem.startswith("title:"):
        return "title: without a heading a reader cannot tell what the note is about at a glance."
    if problem.startswith("duplicate-line:"):
        return "duplicate-line: a repeated line may be a copy-paste error and makes the note harder to trust."
    if problem.startswith("file:"):
        return "file: the file could not be read, so its contents could not be checked."
    return "problem: " + problem


def scan_dir(root, explain=False, only_errors=False):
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
    return {"files": files, "totals": totals}


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    json_mode = "--json" in args
    explain = "--explain" in args
    only_errors = "--only-errors" in args
    args = [a for a in args if a not in ("--json", "--explain", "--only-errors")]
    if not args or len(args) > 1 or any(a.startswith("-") for a in args):
        print("usage: opp_check.py [--json] [--explain] [--only-errors] <dir>", file=sys.stderr)
        return 2
    root = Path(args[0])
    if not root.is_dir():
        print("error: missing directory %s" % args[0], file=sys.stderr)
        return 1
    result = scan_dir(root, explain=explain, only_errors=only_errors)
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
        print("opp_check: files=%d clean=%d files_with_problems=%d problems=%d" % (t["files"], t["clean"], t["files_with_problems"], t["problems"]))
    return 0 if result["totals"]["problems"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
