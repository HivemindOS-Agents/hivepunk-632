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
YamlError = SubsetError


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
    return "null"


def _strip_comment(s):
    in_single = False
    in_double = False
    i = 0
    while i < len(s):
        ch = s[i]
        if in_double:
            if ch == "\\":
                i += 2
                continue
            if ch == '"':
                in_double = False
        elif in_single:
            if ch == "'":
                if i + 1 < len(s) and s[i + 1] == "'":
                    i += 2
                    continue
                in_single = False
        else:
            if ch == '"':
                in_double = True
            elif ch == "'":
                in_single = True
            elif ch == "#" and (i == 0 or s[i - 1] in " \t"):
                return s[:i].rstrip()
        i += 1
    return s.rstrip()


def _plain_scalar(s, dups=None):
    s = s.strip()
    if s == "" or s in ("~", "null", "Null", "NULL"):
        return None
    if s[0] in "&*!|>%@`":
        raise SubsetError("unsupported indicator")
    if s.startswith("- ") or s == "-":
        raise SubsetError("invalid scalar")
    if s[0] in '"\'':
        return _quoted_scalar(s)
    if s[0] in "[{":
        raise SubsetError("invalid flow in scalar")
    if ": " in s or s.endswith(":"):
        raise SubsetError("invalid scalar")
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


def _quoted_scalar(s):
    s = s.strip()
    if len(s) < 2:
        raise SubsetError("unterminated quote")
    q = s[0]
    if q == '"':
        if len(s) < 2 or s[-1] != '"':
            raise SubsetError("unterminated quote")
        body = s[1:-1]
        out = []
        i = 0
        while i < len(body):
            if body[i] == "\\" and i + 1 < len(body):
                nxt = body[i + 1]
                out.append({"n": "\n", "t": "\t", '"': '"', "\\": "\\"}.get(nxt, nxt))
                i += 2
            elif body[i] == '"':
                raise SubsetError("unterminated quote")
            else:
                out.append(body[i])
                i += 1
        return "".join(out)
    if q == "'":
        if len(s) < 2 or s[-1] != "'":
            raise SubsetError("unterminated quote")
        body = s[1:-1]
        if "'" in body.replace("''", ""):
            raise SubsetError("unterminated quote")
        return body.replace("''", "'")
    raise SubsetError("invalid quote")


class _Flow:
    def __init__(self, text, dups):
        self.text = text
        self.pos = 0
        self.dups = dups

    def skip(self):
        while self.pos < len(self.text) and self.text[self.pos] in " \t\n":
            self.pos += 1

    def peek(self):
        self.skip()
        return self.text[self.pos] if self.pos < len(self.text) else ""

    def expect(self, ch):
        self.skip()
        if self.pos >= len(self.text) or self.text[self.pos] != ch:
            raise SubsetError("unterminated flow")
        self.pos += 1

    def parse_value(self):
        ch = self.peek()
        if ch == "[":
            return self.parse_seq()
        if ch == "{":
            return self.parse_map()
        if ch in '"\'':
            return self.parse_quoted()
        return self.parse_plain()

    def parse_seq(self):
        self.expect("[")
        items = []
        if self.peek() == "]":
            self.pos += 1
            return items
        while True:
            items.append(self.parse_value())
            ch = self.peek()
            if ch == ",":
                self.pos += 1
                continue
            if ch == "]":
                self.pos += 1
                return items
            raise SubsetError("unterminated flow")

    def parse_map(self):
        self.expect("{")
        obj = {}
        if self.peek() == "}":
            self.pos += 1
            return obj
        while True:
            self.skip()
            start = self.pos
            while self.pos < len(self.text) and self.text[self.pos] not in ":,}":
                self.pos += 1
            if self.pos >= len(self.text) or self.text[self.pos] != ":":
                raise SubsetError("invalid flow mapping")
            key_raw = self.text[start:self.pos].strip()
            if not key_raw:
                raise SubsetError("invalid flow mapping")
            if key_raw[0] in '"\'':
                key = _quoted_scalar(key_raw)
            else:
                key = key_raw
            self.pos += 1
            val = self.parse_value()
            if key in obj:
                self.dups.append(key)
            obj[key] = val
            ch = self.peek()
            if ch == ",":
                self.pos += 1
                continue
            if ch == "}":
                self.pos += 1
                return obj
            raise SubsetError("unterminated flow")

    def parse_quoted(self):
        quote = self.text[self.pos]
        i = self.pos + 1
        while i < len(self.text):
            if quote == '"' and self.text[i] == "\\":
                i += 2
                continue
            if self.text[i] == quote:
                if quote == "'" and i + 1 < len(self.text) and self.text[i + 1] == "'":
                    i += 2
                    continue
                raw = self.text[self.pos:i + 1]
                self.pos = i + 1
                return _quoted_scalar(raw)
            i += 1
        raise SubsetError("unterminated quote")

    def parse_plain(self):
        start = self.pos
        while self.pos < len(self.text) and self.text[self.pos] not in ",}]" :
            self.pos += 1
        raw = self.text[start:self.pos].strip()
        if raw == "":
            raise SubsetError("invalid flow value")
        if raw[0] in "&*!|>%@`":
            raise SubsetError("unsupported indicator")
        return _plain_scalar(raw)


def _parse_inline(raw, dups):
    s = _strip_comment(raw.strip())
    if s == "":
        return None
    if s[0] in "[{":
        parser = _Flow(s, dups)
        value = parser.parse_value()
        parser.skip()
        if parser.pos != len(s):
            raise SubsetError("invalid flow")
        return value
    if s[0] in "&*!|>%@`":
        raise SubsetError("unsupported indicator")
    if s[0] in '"\'':
        return _quoted_scalar(s)
    if any(c in s for c in "[]{}"):
        raise SubsetError("unterminated flow")
    return _plain_scalar(s)


def _lines(text):
    out = []
    for raw in text.splitlines():
        if "\t" in raw:
            raise SubsetError("tab character")
        stripped = raw.strip()
        if not stripped or stripped.startswith("#"):
            continue
        if stripped in ("---", "..."):
            continue
        if stripped.startswith("--- "):
            stripped = stripped[4:].strip()
            if not stripped:
                continue
            out.append((0, stripped, stripped))
            continue
        indent = len(raw) - len(raw.lstrip(" "))
        out.append((indent, _strip_comment(stripped), raw))
    return out


def _split_kv(content):
    m = re.match(r"^([^:#][^:]*?):(?:\s+(.*)|\s*)$", content)
    if not m:
        raise SubsetError("invalid line: " + content)
    key = m.group(1).strip()
    if len(key) >= 2 and key[0] == key[-1] and key[0] in '"\'':
        key = _quoted_scalar(key)
    else:
        key = key.strip('"')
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
        first = self.lines[0][1]
        if len(self.lines) == 1 and not (first == "-" or first.startswith("- ")):
            if first.startswith("[") or first.startswith("{") or first[0] in '"\'':
                value = _parse_inline(first, self.dups)
                self.pos = 1
                return value
            if not re.match(r"^[^:]+:(?:\s|$)", first):
                # bare scalar token: must be single token-ish line
                token = first.split()
                if len(token) != 1:
                    raise SubsetError("invalid line: " + first)
                value = _parse_inline(first, self.dups)
                self.pos = 1
                return value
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
        if cur[1].startswith("[") or cur[1].startswith("{"):
            self.pos += 1
            return _parse_inline(cur[1], self.dups)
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
                    item[key] = _parse_inline(val, self.dups)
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
                items.append(_parse_inline(content, self.dups))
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
                obj[key] = _parse_inline(val, self.dups)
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
    lines = _lines(text)
    parser = _Parser(lines)
    try:
        value = parser.parse()
    except SubsetError:
        raise
    except Exception as exc:
        raise SubsetError(str(exc))
    return value, sorted(set(parser.dups))


parse_subset = parse_text
parse = parse_text
parse_doc = parse_text
parse_yaml = parse_text


def lint_text(text):
    try:
        value, dups = parse_text(text)
    except SubsetError as exc:
        return ["parse: invalid YAML (%s)" % exc], None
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
