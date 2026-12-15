#!/usr/bin/env python3
"""Offline stdlib conflict-marker scanner. Input is data only.

Mirrors app/index.html: a line starting with <<<<<<< is an open marker,
a line that is exactly ======= is a separator marker, and a line
starting with >>>>>>> is a close marker.
"""
import json
import sys

OPEN = "<<<<<<<"
SEP = "======="
CLOSE = ">>>>>>>"
REPORT_SEP = "---"


def scan_text(name, text):
    markers = []
    counts = {"open": 0, "sep": 0, "close": 0}
    for i, line in enumerate(str(text).splitlines(), 1):
        if line.startswith(OPEN):
            kind = "open"
        elif line.strip() == SEP:
            kind = "sep"
        elif line.startswith(CLOSE):
            kind = "close"
        else:
            continue
        counts[kind] += 1
        markers.append({"line": i, "kind": kind, "text": line})
    has = bool(markers)
    return {
        "file": name,
        "markers": markers,
        "markerCount": len(markers),
        "openCount": counts["open"],
        "sepCount": counts["sep"],
        "closeCount": counts["close"],
        "hasConflict": has,
        "conflicted": has,
        "status": "Conflicted" if has else "Clean",
        "ok": not has,
    }


def build_report(results):
    sections = []
    for res in results:
        lines = [REPORT_SEP, "File: " + res["file"],
                 "Markers: " + str(res["markerCount"]),
                 "Status: " + res["status"]]
        for m in res["markers"]:
            lines.append("  line %d: %s" % (m["line"], m["text"]))
        sections.append("\n".join(lines))
    sep_line = REPORT_SEP + "\n"
    out = "Conflict marker report\n" + sep_line + ("\n" + sep_line).join(sections)
    if sections:
        out += "\n" + REPORT_SEP
    return out


MARKED_SAMPLE = ("line one\n<<<<<<< HEAD\nours\n=======\n"
                 "theirs\n>>>>>>> feature-branch\nline last\n")
CLEAN_SAMPLE = "line one\nno markers here\nline last\n"


def _read(name, cache):
    if name == "-":
        if cache[0] is None:
            cache[0] = sys.stdin.read()
        return cache[0]
    with open(name, "r", encoding="utf-8") as f:
        return f.read()


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    fmt = "text"
    report = False
    files = []
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--format":
            i += 1
            if i >= len(argv):
                print("usage: conflict_marker_page.py [--format text|json] [--report] file...", file=sys.stderr)
                return 2
            fmt = argv[i]
        elif a.startswith("--format="):
            fmt = a[len("--format="):]
        elif a == "--report":
            report = True
        elif a in ("-h", "--help"):
            print("usage: conflict_marker_page.py [--format text|json] [--report] file...")
            return 0
        elif a.startswith("-") and a != "-":
            print("unknown option: %s" % a, file=sys.stderr)
            return 2
        else:
            files.append(a)
        i += 1
    if fmt not in ("text", "json"):
        print("bad --format: %s" % fmt, file=sys.stderr)
        return 2
    if not files:
        print("usage: conflict_marker_page.py [--format text|json] [--report] file...", file=sys.stderr)
        return 2
    results = []
    exit_code = 0
    cache = [None]
    for name in files:
        try:
            text = _read(name, cache)
        except Exception as e:
            results.append({"file": name, "markers": [], "markerCount": 0,
                            "openCount": 0, "sepCount": 0, "closeCount": 0,
                            "hasConflict": False, "conflicted": False,
                            "status": "error: %s" % e, "ok": False})
            exit_code = 2
            continue
        res = scan_text(name, text)
        results.append(res)
        if res["hasConflict"] and exit_code == 0:
            exit_code = 1
    if fmt == "json":
        print(json.dumps(results))
        return exit_code
    if report:
        print(build_report(results))
    else:
        for res in results:
            print("%s: %s (%d marker(s))" % (res["file"], res["status"], res["markerCount"]))
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
