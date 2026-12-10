#!/usr/bin/env python3
"""Offline SKILL.md frontmatter checker. Stdlib only.

Parses leading --- front matter and flags: no front matter, unclosed
front matter, duplicate top-level keys, and missing/empty `name` or
`description` keys. Exit 0=clean, 1=problems, 2=usage error.
Input may be files/directories or '-' for stdin (read once, cached).
BOM and CRLF/CR line endings are tolerated in files and stdin.
UNTESTED until host self-test passes (SELFTEST_OUTPUT.md).
"""
import json, os, re, sys

REQUIRED = ("name", "description")
_KEY_RE = re.compile(r"^([A-Za-z0-9_][A-Za-z0-9_-]*)\s*:\s*(.*)$")
_STDIN_TEXT = None

def _problem(path, code, message, line=None):
    p = {"path": path, "code": code, "message": message}
    if line is not None:
        p["line"] = line
    return p

def _read_stdin():
    global _STDIN_TEXT
    if _STDIN_TEXT is None:
        buf = getattr(sys.stdin, "buffer", None)
        if buf is not None:
            data = buf.read()
            _STDIN_TEXT = data.decode("utf-8-sig", errors="replace") if isinstance(data, (bytes, bytearray)) else str(data)
        else:
            _STDIN_TEXT = sys.stdin.read()
    return _STDIN_TEXT

def parse_front_matter(text):
    """Return (fields, problems, closed).
    fields: dict key -> (value, line_no) first occurrence.
    problems: list of (code, message, line) before path is attached.
    Handles leading BOM (even if encoded text survived decoding) and
    CRLF/CR via splitlines(). A closing delimiter is a line that
    is exactly --- or ... (trailing spaces allowed)."""
    problems = []
    fields = {}
    seen = {}
    if isinstance(text, (bytes, bytearray)):
        text = bytes(text).decode("utf-8-sig", errors="replace")
    lines = text.lstrip("\ufeff").splitlines()
    if not lines or lines[0].strip() != "---":
        problems.append(("no_front_matter", "file does not start with --- front matter", 1 if lines else None))
        return fields, problems, False
    close_idx = None
    for i in range(1, len(lines)):
        if lines[i].strip() in ("---", "..."):
            close_idx = i
            break
    if close_idx is None:
        problems.append(("unclosed_front_matter", "front matter opened with --- but never closed", 1))
        end = len(lines)
    else:
        end = close_idx
    for i in range(1, end):
        raw = lines[i]
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        if raw[0] in " \t":
            continue
        m = _KEY_RE.match(raw)
        if not m:
            continue
        key, value = m.group(1), m.group(2).strip()
        lineno = i + 1
        if key in seen:
            problems.append(("duplicate_key", "duplicate key %r (first on line %d)" % (key, seen[key]), lineno))
            continue
        seen[key] = lineno
        fields[key] = (value, lineno)
    if close_idx is None:
        return fields, problems, False
    return fields, problems, True

def check_text(text, path="<stdin>"):
    fields, raw_problems, closed = parse_front_matter(text)
    problems = [_problem(path, c, m, ln) for c, m, ln in raw_problems]
    if any(p["code"] != "no_front_matter" for p in problems) or closed or fields:
        for req in REQUIRED:
            if req not in fields:
                problems.append(_problem(path, "missing_key", "missing required key %r" % req))
            elif not fields[req][0].strip().strip('"\''):
                problems.append(_problem(path, "empty_key", "required key %r has empty value" % req, fields[req][1]))
    if any(p["code"] == "unclosed_front_matter" for p in problems):
        for req in REQUIRED:
            if req not in fields and not any(p["code"] == "missing_key" and req in p["message"] for p in problems):
                problems.append(_problem(path, "missing_key", "missing required key %r" % req))
    return {"path": path, "ok": not problems, "problems": problems, "keys": sorted(fields)}

def check_file(path):
    if path == "-":
        return check_text(_read_stdin(), "<stdin>")
    try:
        with open(path, encoding="utf-8-sig", errors="replace") as f:
            text = f.read()
    except OSError as e:
        return {"path": path, "ok": False, "keys": [], "problems": [_problem(path, "read_error", str(e))]}
    return check_text(text, path)

def collect_targets(paths):
    files = []
    for p in paths:
        if p == "-":
            files.append(p)
        elif os.path.isdir(p):
            for root, dirs, names in os.walk(p):
                dirs.sort()
                for n in sorted(names):
                    if n.lower() == "skill.md" or n.lower().endswith(".md"):
                        files.append(os.path.join(root, n))
        elif os.path.isfile(p):
            files.append(p)
        else:
            raise ValueError("no such file or directory: %r" % p)
    return sorted(files, key=lambda x: (x != "-", x)) if "-" in files and len(files) > 1 else files

USAGE = "usage: frontmatter_lint.py [--json] FILE|DIR|- [FILE|DIR|- ...]  ('-' reads stdin)"

def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    use_json = False
    paths = []
    for a in args:
        if a == "--json":
            use_json = True
        elif a in ("-h", "--help"):
            print(USAGE); return 0
        elif a == "-":
            paths.append(a)
        elif a.startswith("-"):
            print(USAGE, file=sys.stderr); print("error: unknown argument %r" % a, file=sys.stderr); return 2
        else:
            paths.append(a)
    if not paths:
        print(USAGE, file=sys.stderr); print("error: at least one FILE, DIR or '-' required", file=sys.stderr); return 2
    try:
        files = collect_targets(paths)
    except ValueError as e:
        print(USAGE, file=sys.stderr); print("error: %s" % e, file=sys.stderr); return 2
    if not files:
        print(USAGE, file=sys.stderr); print("error: no markdown files found", file=sys.stderr); return 2
    results = [check_file(f) for f in files]
    problems = [p for r in results for p in r["problems"]]
    summary = {"files": results, "checked": len(results), "clean": sum(1 for r in results if r["ok"]), "problems": len(problems), "ok": not problems}
    if use_json:
        print(json.dumps(summary, indent=2))
    else:
        for r in results:
            if r["ok"]:
                print("%s: OK (%s)" % (r["path"], ", ".join(r["keys"]) or "no keys"))
            else:
                for p in r["problems"]:
                    loc = "%s:%s" % (p["path"], p["line"]) if p.get("line") else p["path"]
                    print("%s: [%s] %s" % (loc, p["code"], p["message"]))
        print("checked: %d clean: %d problems: %d" % (summary["checked"], summary["clean"], summary["problems"]))
    return 0 if not problems else 1

if __name__ == "__main__":
    raise SystemExit(main())
