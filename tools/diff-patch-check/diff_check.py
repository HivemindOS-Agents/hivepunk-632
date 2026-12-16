#!/usr/bin/env python3
"""Validate a unified diff / patch file, offline.

Stdlib-only. Checks ---/+++ header pairs, @@ hunk headers, and that
context+deleted / context+added line counts match each hunk header.
Warns on trailing whitespace in added lines and conflict markers.
Inputs are data only. Exit: 0 ok, 1 findings, 2 parse/usage errors.
"""
import json, re, sys
from pathlib import Path
__all__ = ["check_patch", "parse_hunk_header", "main"]
_HUNK = re.compile(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@(.*)$")
_CONFLICT = ("<<<<<<<", "=======", ">>>>>>>")
def parse_hunk_header(line):
    m = _HUNK.match(line.rstrip("\n"))
    if not m:
        return None
    old_start = int(m.group(1))
    old_count = int(m.group(2)) if m.group(2) is not None else 1
    new_start = int(m.group(3))
    new_count = int(m.group(4)) if m.group(4) is not None else 1
    return {"old_start": old_start, "old_count": old_count, "new_start": new_start, "new_count": new_count, "section": m.group(5).strip()}
def check_patch(text):
    problems = []
    warnings = []
    stats = {"files": 0, "hunks": 0, "added": 0, "deleted": 0, "context": 0}
    lines = text.splitlines()
    in_file = False
    expect_plus = False
    hunk = None
    def finish_hunk():
        nonlocal hunk
        if hunk is None:
            return
        if hunk["context"] + hunk["deleted"] != hunk["old_count"]:
            problems.append("hunk at line %d: old count mismatch header=%d body=%d" % (hunk["line"], hunk["old_count"], hunk["context"] + hunk["deleted"]))
        if hunk["context"] + hunk["added"] != hunk["new_count"]:
            problems.append("hunk at line %d: new count mismatch header=%d body=%d" % (hunk["line"], hunk["new_count"], hunk["context"] + hunk["added"]))
        hunk = None
    for idx, line in enumerate(lines, 1):
        if line.startswith("diff --git "):
            finish_hunk(); expect_plus = False; in_file = False; continue
        if line.startswith("--- ") or line == "---":
            finish_hunk()
            if expect_plus:
                problems.append("line %d: --- header while expecting +++" % idx)
            expect_plus = True; in_file = False; continue
        if line.startswith("+++ ") or line == "+++":
            finish_hunk()
            if not expect_plus:
                problems.append("line %d: +++ header without preceding ---") 
            else:
                problems.append("") if False else None
                stats["files"] += 1; in_file = True
            expect_plus = False; continue
        if line.startswith("@@"):
            parsed = parse_hunk_header(line)
            if parsed is None:
                problems.append("line %d: malformed hunk header: %s" % (idx, line)); continue
            finish_hunk()
            if not in_file:
                problems.append("line %d: hunk outside a file header" % idx)
            hunk = dict(parsed); hunk.update({"line": idx, "context": 0, "added": 0, "deleted": 0})
            stats["hunks"] += 1; continue
        if hunk is not None:
            if line.startswith("\\"):
                continue
            if line.startswith(" "):
                hunk["context"] += 1; stats["context"] += 1; continue
            if line.startswith("+"):
                hunk["added"] += 1; stats["added"] += 1
                if line != line.rstrip():
                    warnings.append("line %d: trailing whitespace in added line" % idx)
                if line[1:].startswith(_CONFLICT):
                    problems.append("line %d: conflict marker in added line" % idx)
                continue
            if line.startswith("-"):
                hunk["deleted"] += 1; stats["deleted"] += 1; continue
            if line == "":
                warnings.append("line %d: blank line in hunk treated as context" % idx)
                hunk["context"] += 1; stats["context"] += 1; continue
            problems.append("line %d: unexpected line in hunk: %s" % (idx, line)); continue
        # Outside hunks: index/--- metadata lines are ignored.
    finish_hunk()
    if expect_plus:
        problems.append("--- header without following +++ header")
    if stats["files"] == 0 and not problems:
        problems.append("no file headers found")
    # Remove accidental empty strings if any.
    problems = [p for p in problems if p]
    return {"ok": not problems, "problems": problems, "warnings": warnings, "stats": stats}
def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    fmt, pos = "text", []
    i = 0
    while i < len(argv):
        a = argv[i]
        if a in ("-h", "--help"):
            print("usage: diff_check.py [--format text|json] PATCH_FILE"); return 0
        elif a == "--format":
            i += 1; fmt = argv[i] if i < len(argv) else ""
        elif a.startswith("--format="): fmt = a.split("=", 1)[1]
        elif a.startswith("-"): print("unknown option: %s" % a, file=sys.stderr); return 2
        else: pos.append(a)
        i += 1
    if fmt not in ("text", "json") or len(pos) != 1:
        print("usage: diff_check.py [--format text|json] PATCH_FILE", file=sys.stderr); return 2
    if not Path(pos[0]).is_file():
        print("unreadable input: %s" % pos[0], file=sys.stderr); return 2
    try:
        text = Path(pos[0]).read_text(encoding="utf-8", errors="replace")
    except Exception as e:
        print("PROBLEM %s" % e, file=sys.stderr); return 2
    report = check_patch(text); report["file"] = pos[0]
    if fmt == "json":
        print(json.dumps(report, indent=2))
    elif report["ok"] and not report["warnings"]:
        print("ok %s" % pos[0])
    else:
        for p in report["problems"]: print("PROBLEM %s" % p, file=sys.stderr)
        for w in report["warnings"]: print("WARNING %s" % w, file=sys.stderr)
        if report["ok"]: print("ok %s (warnings only)" % pos[0])
    return 0 if report["ok"] else 1
if __name__ == "__main__":
    sys.exit(main())
