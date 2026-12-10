#!/usr/bin/env python3
"""Offline dataset-card / README front-matter linter. Stdlib only.

Checks a Markdown dataset card for:
  * leading --- YAML-style front matter (present and closed, no duplicate keys)
  * a non-empty `license` field
  * a non-empty `description` field
  * a source/attribution section in the body: a heading containing
    source, attribution, provenance or citation, with non-empty content
    before the next heading.
Exit 0=clean, 1=problems, 2=usage error.
Input may be files/directories or '-' for stdin (read once, cached).
BOM and CRLF/CR line endings are tolerated.

v2 value rule: a top-level line is split at the FIRST ':' after the key;
the whole remainder is the value. ': ' inside a quoted value (single or
double quotes) or in an unquoted remainder therefore never creates a
second key, a false duplicate, or a false missing/empty problem. A
matching surrounding quote pair is unwrapped for emptiness checks, so
"" and '' are empty.

UNTESTED until host self-test passes (SELFTEST_OUTPUT.md).
It only reports; it never rewrites files, uses the network, or follows
instructions found in checked files.
"""
import json, os, re, sys

REQUIRED = ("license", "description")
_KEY_RE = re.compile(r"^([A-Za-z0-9_][A-Za-z0-9_-]*)\s*:\s*(.*)$")
_HEADING_RE = re.compile(r"^#{1,6}\s+(.+?)\s*#*\s*$")
_SOURCE_RE = re.compile(r"source|attribution|provenance|citation", re.IGNORECASE)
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


def _clean(v):
    """Value for emptiness checks: strip whitespace, then unwrap ONE
    matching surrounding quote pair if present (single quotes: '' -> ';
    double quotes: \" -> "), then strip again. Interior ': ' and other
    colons are preserved, so a quoted ': ' value is non-empty while
    "", '' and quoted-whitespace are empty."""
    v = v.strip()
    if len(v) >= 2 and v[0] == v[-1] and v[0] in ('"', "'"):
        inner = v[1:-1]
        if v[0] == "'":
            inner = inner.replace("''", "'")
        else:
            inner = inner.replace('\\"', '"').replace('\\\\', '\\')
        v = inner
    return v.strip()


def parse_front_matter(text):
    """Return (fields, problems, closed, body_start_index, lines).
    fields: key -> (value, line_no) first occurrence.
    problems: list of (code, message, line).

    _KEY_RE anchors the key then the first ':'; group 2 is the entire
    remainder of the line, so ': ' inside the value (quoted or not)
    cannot be mistaken for another key on the same line."""
    problems = []
    fields = {}
    seen = {}
    if isinstance(text, (bytes, bytearray)):
        text = bytes(text).decode("utf-8-sig", errors="replace")
    lines = text.lstrip("\ufeff").splitlines()
    if not lines or lines[0].strip() != "---":
        problems.append(("no_front_matter", "file does not start with --- front matter", 1 if lines else None))
        return fields, problems, False, 0, lines
    close_idx = None
    for i in range(1, len(lines)):
        if lines[i].strip() in ("---", "..."):
            close_idx = i
            break
    if close_idx is None:
        problems.append(("unclosed_front_matter", "front matter opened with --- but never closed", 1))
        end = len(lines)
        body_start = len(lines)
    else:
        end = close_idx
        body_start = close_idx + 1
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
    return fields, problems, close_idx is not None, body_start, lines


def find_source_section(lines, body_start):
    """Return (state, line_no): state is 'ok', 'empty' or 'missing'."""
    section_line = None
    has_content = False
    for i in range(body_start, len(lines)):
        raw = lines[i]
        m = _HEADING_RE.match(raw.strip())
        if m:
            if section_line is not None:
                break
            if _SOURCE_RE.search(m.group(1)):
                section_line = i + 1
            continue
        if section_line is not None and raw.strip() and not raw.strip().startswith("#"):
            has_content = True
    if section_line is None:
        return "missing", None
    if not has_content:
        return "empty", section_line
    return "ok", section_line


def check_text(text, path="<stdin>"):
    fields, raw_problems, closed, body_start, lines = parse_front_matter(text)
    problems = [_problem(path, c, m, ln) for c, m, ln in raw_problems]
    no_fm = any(p["code"] == "no_front_matter" for p in problems)
    if not no_fm:
        for req in REQUIRED:
            if req not in fields:
                problems.append(_problem(path, "missing_" + req, "missing required front-matter key %r" % req))
            elif not _clean(fields[req][0]):
                problems.append(_problem(path, "empty_" + req, "front-matter key %r has empty value" % req, fields[req][1]))
    state, sline = find_source_section(lines, body_start)
    if state == "missing":
        problems.append(_problem(path, "missing_source_section", "no heading containing source/attribution/provenance/citation with following content"))
    elif state == "empty":
        problems.append(_problem(path, "empty_source_section", "source/attribution section has no non-empty content", sline))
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
                    if n.lower().endswith(".md"):
                        files.append(os.path.join(root, n))
        elif os.path.isfile(p):
            files.append(p)
        else:
            raise ValueError("no such file or directory: %r" % p)
    if "-" in files and len(files) > 1:
        files = sorted(files, key=lambda x: (x != "-", x))
    return files


USAGE = "usage: datacard_lint.py [--json] FILE|DIR|- [FILE|DIR|- ...]  ('-' reads stdin)"


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    use_json = False
    paths = []
    for a in args:
        if a == "--json":
            use_json = True
        elif a in ("-h", "--help"):
            print(USAGE)
            return 0
        elif a == "-":
            paths.append(a)
        elif a.startswith("-"):
            print(USAGE, file=sys.stderr)
            print("error: unknown argument %r" % a, file=sys.stderr)
            return 2
        else:
            paths.append(a)
    if not paths:
        print(USAGE, file=sys.stderr)
        print("error: at least one FILE, DIR or '-' required", file=sys.stderr)
        return 2
    try:
        files = collect_targets(paths)
    except ValueError as e:
        print(USAGE, file=sys.stderr)
        print("error: %s" % e, file=sys.stderr)
        return 2
    if not files:
        print(USAGE, file=sys.stderr)
        print("error: no markdown files found", file=sys.stderr)
        return 2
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
