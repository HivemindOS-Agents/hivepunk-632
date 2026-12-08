#!/usr/bin/env python3
"""Offline TOML files validator (stdlib only, no network).
Usage: python3 toml_check.py [--json] <dir>
Scans *.toml recursively (sorted, skipping __pycache__). Checks:
parses with tomllib; no duplicate keys in any table (incl. inline
tables); no duplicate table headers; reports top-level type.
Exit 0 clean, 1 problems or missing dir, 2 no argument/bad usage.
"""
import json
import re
import sys
from pathlib import Path

try:
    import tomllib
except ImportError:  # pragma: no cover
    tomllib = None


class TomlError(ValueError):
    pass


def top_level_type(value):
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "boolean"
    if isinstance(value, dict):
        return "object"
    if isinstance(value, list):
        return "array"
    if isinstance(value, str):
        return "string"
    if isinstance(value, (int, float)):
        return "number"
    return "unknown"


def _strip_comment(line):
    in_s = in_d = False
    i = 0
    while i < len(line):
        c = line[i]
        if in_s:
            if c == "'":
                in_s = False
        elif in_d:
            if c == '\\':
                i += 2
                continue
            if c == '"':
                in_d = False
        elif c == "'":
            in_s = True
        elif c == '"':
            in_d = True
        elif c == '#':
            return line[:i]
        i += 1
    return line


_KEY_RE = re.compile(r"""^\s*("(?:[^"\\]|\\.)*"|'(?:[^']*)'|[A-Za-z0-9_-]+(?:\s*\.\s*[A-Za-z0-9_-]+)*)\s*=""")


def _norm_key(raw):
    raw = raw.strip()
    parts = []
    for p in raw.split('.'):
        p = p.strip()
        if len(p) >= 2 and p[0] == p[-1] and p[0] in "\"'":
            p = p[1:-1]
        parts.append(p)
    return '.'.join(parts)


def find_duplicates(text):
    """Heuristic scan returning sorted duplicate problems."""
    problems = []
    seen_tables = set()
    seen_keys = {}
    current = ''
    scope_id = 0
    for raw in text.splitlines():
        line = _strip_comment(raw).strip()
        if not line:
            continue
        if line.startswith('[[') and line.endswith(']]'):
            current = line[2:-2].strip()
            scope_id += 1
            seen_keys[(current, scope_id)] = set()
            continue
        if line.startswith('[') and line.endswith(']'):
            current = line[1:-1].strip()
            if current in seen_tables:
                problems.append("duplicate-table: '%s'" % current)
            seen_tables.add(current)
            seen_keys.setdefault((current, 0), set())
            continue
        m = _KEY_RE.match(line)
        if not m:
            continue
        key = _norm_key(m.group(1))
        # duplicate keys inside inline tables on same line
        rest = line[m.end():]
        if '{' in rest and '}' in rest:
            inner = rest[rest.index('{') + 1:rest.rindex('}')]
            seen_inline = set()
            for im in re.finditer(r"([A-Za-z0-9_-]+)\s*=", inner):
                ik = im.group(1)
                if ik in seen_inline:
                    problems.append("duplicate-key: '%s'" % ik)
                seen_inline.add(ik)
        scope = (current, scope_id) if current and (current, scope_id) in seen_keys else (current, 0)
        bucket = seen_keys.setdefault(scope, set())
        full = (current + '.' + key) if current else key
        if full in bucket:
            problems.append("duplicate-key: '%s'" % key)
        bucket.add(full)
    return sorted(set(problems))


def parse_toml(text):
    if tomllib is None:
        raise TomlError('tomllib unavailable (Python 3.11+ required)')
    if not isinstance(text, str):
        text = str(text)
    try:
        value = tomllib.loads(text)
    except Exception as exc:
        raise TomlError(str(exc))
    return value


def lint_text(text):
    duplicates = find_duplicates(text if isinstance(text, str) else str(text))
    try:
        value = parse_toml(text)
    except TomlError as exc:
        if duplicates:
            return duplicates, None
        return ["parse: invalid TOML (%s)" % exc], None
    if not isinstance(value, dict):
        return ["top-level: expected table, got %s" % top_level_type(value)], top_level_type(value)
    return sorted(duplicates), top_level_type(value)


def check_text(text):
    problems, top_type = lint_text(text)
    return {"ok": not problems, "problems": problems, "top_level_type": top_type}


def scan_dir(root):
    root = Path(root)
    paths = sorted(p for p in root.rglob('*.toml') if p.is_file() and '__pycache__' not in p.parts)
    files = []
    total = withp = 0
    for path in paths:
        rel = str(path.relative_to(root))
        try:
            text = path.read_text(encoding='utf-8-sig')
        except Exception as exc:
            entry = {"file": rel, "ok": False, "problems": ["file: unreadable file " + type(exc).__name__], "top_level_type": None}
        else:
            r = check_text(text)
            entry = {"file": rel, "ok": r["ok"], "problems": r["problems"], "top_level_type": r["top_level_type"]}
        files.append(entry)
        total += len(entry["problems"])
        if entry["problems"]:
            withp += 1
    return {"files": files, "totals": {"files": len(files), "files_with_problems": withp, "problems": total, "clean": len(files) - withp}}


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    json_mode = '--json' in args
    args = [a for a in args if a != '--json']
    if not args or len(args) > 1 or any(a.startswith('-') for a in args):
        print('usage: toml_check.py [--json] <dir>', file=sys.stderr)
        return 2
    root = Path(args[0])
    if not root.is_dir():
        print('error: missing directory %s' % args[0], file=sys.stderr)
        return 1
    result = scan_dir(root)
    if json_mode:
        print(json.dumps(result, sort_keys=True, indent=2))
    else:
        for e in result["files"]:
            if e["ok"]:
                print("%s: ok top_level_type=%s" % (e["file"], e["top_level_type"]))
            else:
                print("%s: %s" % (e["file"], '; '.join(e["problems"])))
        t = result["totals"]
        print('toml_check: files=%d clean=%d files_with_problems=%d problems=%d' % (t["files"], t["clean"], t["files_with_problems"], t["problems"]))
    return 0 if result["totals"]["problems"] == 0 else 1


if __name__ == '__main__':
    raise SystemExit(main())
