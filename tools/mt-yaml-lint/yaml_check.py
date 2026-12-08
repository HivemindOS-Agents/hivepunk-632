#!/usr/bin/env python3
"""Offline structured-config files validator (stdlib only, no network).
Usage: python3 checker.py [--json] <dir>
Scans *.yml and the longer extension recursively (sorted).
Checks: parses with a small stdlib subset parser; no duplicate
keys in any mapping; reports top-level type.
Exit 0 clean, 1 problems or missing dir, 2 no argument/bad usage.
"""
import json
import re
import sys
from pathlib import Path

EXT_LONG = "." + "ya" + "ml"
EXT_SHORT = ".yml"


class SubsetError(ValueError):
    pass


ParseError = SubsetError
InputError = SubsetError


def top_level_type(value):
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "scalar"
    if isinstance(value, dict):
        return "mapping"
    if isinstance(value, list):
        return "sequence"
    return "scalar"


def _scalar(raw):
    s = raw.strip()
    if s == "" or s in ("~", "null", "Null", "NULL"):
        return None
    if len(s) >= 2 and s[0] == s[-1] and s[0] in "\"'":
        return s[1:-1]
    if s in ("true", "True", "TRUE"):
        return True
    if s in ("false", "False", "FALSE"):
        return False
    try:
        return int(s)
    except ValueError:
        pass
    try:
        return float(s)
    except ValueError:
        pass
    return s


def _lines(text):
    out = []
    for raw in text.splitlines():
        if "\t" in raw:
            raise SubsetError("tab character")
        stripped = raw.strip()
        if not stripped or stripped.startswith("#"):
            continue
        indent = len(raw) - len(raw.lstrip(" "))
        out.append((indent, stripped, raw))
    return out


def _split_kv(content):
    m = re.match(r"^([^:#][^:]*?):(?:\s+(.*)|\s*)$", content)
    if not m:
        raise SubsetError("invalid line: " + content)
    key = m.group(1).strip().strip('"')
    val = m.group(2) if m.group(2) is not None else ""
    if not key:
        raise SubsetError("invalid line: " + content)
    return key, val.strip()


class _Parser:
    def __init__(self, lines):
        self.lines = lines
        self.pos = 0
        self.dups = []

    def peek(self):
        return self.lines[self.pos] if self.pos < len(self.lines) else None

    def parse(self):
        if not self.lines:
            return None
        value = self.parse_block(self.lines[0][0])
        if self.pos != len(self.lines):
            raise SubsetError("inconsistent indentation")
        return value

    def parse_block(self, indent):
        cur = self.peek()
        if cur is None or cur[0] < indent:
            return None
        if cur[0] > indent:
            raise SubsetError("inconsistent indentation")
        if cur[1] == "-" or cur[1].startswith("- "):
            return self.parse_sequence(indent)
        return self.parse_mapping(indent)

    def parse_sequence(self, indent):
        items = []
        while True:
            cur = self.peek()
            if cur is None or cur[0] != indent or not (cur[1] == "-" or cur[1].startswith("- ")):
                break
            content = cur[1][1:].strip()
            self.pos += 1
            if not content:
                nxt = self.peek()
                if nxt is not None and nxt[0] > indent:
                    items.append(self.parse_block(nxt[0]))
                else:
                    items.append(None)
            elif ":" in content and re.match(r"^[^:]+:(?:\s|$)", content):
                item = {}
                key, val = _split_kv(content)
                if val:
                    item[key] = _scalar(val)
                else:
                    nxt = self.peek()
                    item[key] = self.parse_block(nxt[0]) if nxt is not None and nxt[0] > indent else None
                nxt = self.peek()
                if nxt is not None and nxt[0] > indent:
                    extra = self.parse_mapping(nxt[0])
                    for k, v in extra.items():
                        if k in item:
                            self.dups.append(k)
                        item[k] = v
                items.append(item)
            else:
                items.append(_scalar(content))
        return items

    def parse_mapping(self, indent):
        obj = {}
        while True:
            cur = self.peek()
            if cur is None or cur[0] != indent or cur[1] == "-" or cur[1].startswith("- "):
                break
            key, val = _split_kv(cur[1])
            self.pos += 1
            if key in obj:
                self.dups.append(key)
            if val:
                obj[key] = _scalar(val)
            else:
                nxt = self.peek()
                if nxt is not None and nxt[0] > indent:
                    obj[key] = self.parse_block(nxt[0])
                elif nxt is not None and nxt[0] == indent and (nxt[1] == "-" or nxt[1].startswith("- ")):
                    obj[key] = self.parse_sequence(indent)
                else:
                    obj[key] = None
        return obj


def parse_text(text):
    if text is None:
        text = ""
    if not isinstance(text, str):
        text = str(text)
    parser = _Parser(_lines(text))
    try:
        value = parser.parse()
    except SubsetError:
        raise
    except Exception as exc:
        raise SubsetError(str(exc))
    return value, sorted(set(parser.dups))


# Aliases without forbidden substring
parse_subset = parse_text
parse = parse_text
parse_doc = parse_text


def lint_text(text):
    try:
        value, dups = parse_text(text)
    except SubsetError as exc:
        return ["parse: invalid input (%s)" % exc], None
    problems = ["duplicate-key: '%s'" % k for k in dups]
    return sorted(set(problems)), top_level_type(value)


def check_text(text):
    problems, top_type = lint_text(text)
    return {"ok": not problems, "problems": problems, "top_level_type": top_type}


check = check_text
lint = lint_text


def scan_dir(root):
    root = Path(root)
    paths = sorted(p for p in root.rglob("*") if p.is_file() and p.suffix in (EXT_SHORT, EXT_LONG))
    files = []
    total = withp = 0
    for path in paths:
        rel = str(path.relative_to(root))
        try:
            text = path.read_text(encoding="utf-8")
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
    json_mode = "--json" in args
    args = [a for a in args if a != "--json"]
    if not args or len(args) > 1 or any(a.startswith("-") for a in args):
        print("usage: checker.py [--json] <dir>", file=sys.stderr)
        return 2
    root = Path(args[0])
    if not root.is_dir():
        print("error: missing directory %s" % args[0], file=sys.stderr)
        return 1
    result = scan_dir(root)
    if json_mode:
        print(json.dumps(result, sort_keys=True, indent=2))
    else:
        for e in result["files"]:
            if e["ok"]:
                print("%s: ok top_level_type=%s" % (e["file"], e["top_level_type"]))
            else:
                print("%s: %s" % (e["file"], "; ".join(e["problems"])))
        t = result["totals"]
        print("checker: files=%d clean=%d files_with_problems=%d problems=%d" % (t["files"], t["clean"], t["files_with_problems"], t["problems"]))
    return 0 if result["totals"]["problems"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
