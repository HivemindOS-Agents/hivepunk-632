#!/usr/bin/env python3
"""Offline YAML files validator (stdlib only, no network).
Usage: python3 yaml_check.py [--json] <dir>
Scans *.yaml/*.yml files under a directory (recursive, sorted,
skipping __pycache__). Checks: YAML parses without error in
the documented subset below; no duplicate keys in any mapping
(including nested and flow mappings); reports top-level type
(object, array, string, number, boolean or null). Per-file
problems and totals in stable sorted JSON/text. Exit 0 clean,
1 problems or missing dir, 2 no argument or bad usage.
Subset: block mappings/sequences by indentation, flow
mappings/sequences, plain/single-quoted/double-quoted scalars,
comments, ---/... markers, null/bool/int/float scalars.
Anchors, tags, multi-line scalars and complex keys are not
supported and report a parse problem if encountered.
"""
import json
import re
import sys
from pathlib import Path


class YamlError(ValueError):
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


def _strip_comment(text):
    in_s = False
    in_d = False
    i = 0
    while i < len(text):
        c = text[i]
        if in_s:
            if c == "'":
                in_s = False
        elif in_d:
            if c == "\\":
                i += 2
                continue
            if c == '"':
                in_d = False
        elif c == "'":
            in_s = True
        elif c == '"':
            in_d = True
        elif c == "#" and (i == 0 or text[i - 1] in " \t"):
            return text[:i]
        i += 1
    return text


def _find_mapping_colon(text):
    if not text:
        return -1
    if text[0] in "{[\"'":
        return -1
    depth = 0
    for i, c in enumerate(text):
        if c in "[{":
            depth += 1
        elif c in "]}":
            depth -= 1
        elif c == ":" and depth == 0:
            if i + 1 == len(text) or text[i + 1] in " \t":
                return i
    return -1


_NULL = {"", "~", "null", "Null", "NULL"}
_BOOL = {"true": True, "True": True, "TRUE": True,
         "false": False, "False": False, "FALSE": False}
_INT_RE = re.compile(r"^[+-]?[0-9]+$")
_FLOAT_RE = re.compile(r"^[+-]?(\.[0-9]+|[0-9]+(\.[0-9]*)?)([eE][+-]?[0-9]+)?$")


class FlowParser:
    def __init__(self, text, duplicates, lineno):
        self.s = text
        self.i = 0
        self.duplicates = duplicates
        self.lineno = lineno

    def err(self, msg):
        raise YamlError("line %d: %s" % (self.lineno, msg))

    def ws(self):
        while self.i < len(self.s) and self.s[self.i] in " \t":
            self.i += 1

    def peek(self):
        return self.s[self.i] if self.i < len(self.s) else ""

    def parse(self):
        v = self.value()
        self.ws()
        if self.i != len(self.s):
            self.err("trailing characters in flow value")
        return v

    def value(self):
        self.ws()
        c = self.peek()
        if c == "{":
            return self.obj()
        if c == "[":
            return self.arr()
        if c in "\"'":
            return self.quoted()
        if c in "&*!|>%@`":
            self.err("unsupported YAML feature %r" % c)
        start = self.i
        while self.i < len(self.s) and self.s[self.i] not in ",}]" :
            self.i += 1
        raw = self.s[start:self.i].strip()
        if raw == "":
            self.err("missing value")
        return scalar_value(raw)

    def quoted(self):
        q = self.s[self.i]
        self.i += 1
        out = []
        if q == "'":
            while self.i < len(self.s):
                c = self.s[self.i]
                if c == "'":
                    if self.i + 1 < len(self.s) and self.s[self.i + 1] == "'":
                        out.append("'")
                        self.i += 2
                        continue
                    self.i += 1
                    return "".join(out)
                out.append(c)
                self.i += 1
            self.err("unterminated single-quoted string")
        while self.i < len(self.s):
            c = self.s[self.i]
            if c == '"':
                self.i += 1
                return "".join(out)
            if c == "\\":
                if self.i + 1 >= len(self.s):
                    self.err("bad escape")
                e = self.s[self.i + 1]
                mp = {'"': '"', "\\": "\\", "/": "/", "n": "\n", "t": "\t",
                      "r": "\r", "0": "\0", "b": "\b", "f": "\f"}
                if e == "u":
                    if self.i + 5 >= len(self.s):
                        self.err("bad unicode escape")
                    hexd = self.s[self.i + 2:self.i + 6]
                    try:
                        out.append(chr(int(hexd, 16)))
                    except ValueError:
                        self.err("bad unicode escape")
                    self.i += 6
                    continue
                if e not in mp:
                    self.err("bad escape")
                out.append(mp[e])
                self.i += 2
                continue
            out.append(c)
            self.i += 1
        self.err("unterminated double-quoted string")

    def obj(self):
        self.i += 1
        result = {}
        seen = set()
        self.ws()
        if self.peek() == "}":
            self.i += 1
            return result
        while True:
            self.ws()
            if self.peek() in "\"'":
                key = self.quoted()
            else:
                start = self.i
                while self.i < len(self.s) and self.s[self.i] not in ":,} ":
                    self.i += 1
                key = self.s[start:self.i].strip()
                if not key:
                    self.err("missing mapping key")
            if key in seen and key not in self.duplicates:
                self.duplicates.append(key)
            seen.add(key)
            self.ws()
            if self.peek() != ":":
                self.err("expected ':' in flow mapping")
            self.i += 1
            result[key] = self.value()
            self.ws()
            if self.peek() == ",":
                self.i += 1
                continue
            if self.peek() == "}":
                self.i += 1
                return result
            self.err("expected ',' or '}' in flow mapping")

    def arr(self):
        self.i += 1
        result = []
        self.ws()
        if self.peek() == "]":
            self.i += 1
            return result
        while True:
            result.append(self.value())
            self.ws()
            if self.peek() == ",":
                self.i += 1
                continue
            if self.peek() == "]":
                self.i += 1
                return result
            self.err("expected ',' or ']' in flow sequence")


def scalar_value(raw):
    if raw in _NULL:
        return None
    if raw in _BOOL:
        return _BOOL[raw]
    if _INT_RE.match(raw):
        try:
            return int(raw)
        except ValueError:
            pass
    if _FLOAT_RE.match(raw):
        try:
            return float(raw)
        except ValueError:
            pass
    return raw


def parse_inline(text, duplicates, lineno):
    t = text.strip()
    if t == "":
        return None
    if t[0] in "&*!|>%@`":
        raise YamlError("line %d: unsupported YAML feature %r" % (lineno, t[0]))
    if t[0] in "{[\"'":
        return FlowParser(t, duplicates, lineno).parse()
    if _find_mapping_colon(t) != -1:
        raise YamlError("line %d: unexpected mapping inside scalar" % lineno)
    return scalar_value(t)


def _parse_key(raw, lineno, duplicates):
    t = raw.strip()
    if t == "":
        raise YamlError("line %d: missing mapping key" % lineno)
    if t[0] in "\"'":
        v = FlowParser(t, duplicates, lineno).parse()
        if not isinstance(v, str):
            raise YamlError("line %d: mapping key must be a string" % lineno)
        return v
    if t[0] in "[{&*!|>%@`":
        raise YamlError("line %d: unsupported mapping key" % lineno)
    return t


class BlockParser:
    def __init__(self, lines):
        self.lines = lines  # list of [indent, text, lineno]
        self.pos = 0
        self.duplicates = []

    def peek(self):
        return self.lines[self.pos] if self.pos < len(self.lines) else None

    def parse(self):
        if not self.lines:
            return None
        value = self.node(self.lines[0][0])
        if self.pos != len(self.lines):
            indent, text, lineno = self.lines[self.pos]
            raise YamlError("line %d: unexpected content %r" % (lineno, text))
        return value

    def node(self, indent):
        cur = self.peek()
        if cur is None or cur[0] < indent:
            return None
        if cur[0] > indent:
            raise YamlError("line %d: bad indentation" % cur[2])
        text = cur[1]
        if text == "-" or text.startswith("- "):
            return self.sequence(indent)
        if _find_mapping_colon(text) != -1:
            return self.mapping(indent)
        self.pos += 1
        value = parse_inline(text, self.duplicates, cur[2])
        nxt = self.peek()
        if nxt is not None and nxt[0] > indent:
            raise YamlError("line %d: bad indentation" % nxt[2])
        return value

    def mapping(self, indent):
        result = {}
        seen = set()
        while True:
            cur = self.peek()
            if cur is None or cur[0] != indent:
                break
            text, lineno = cur[1], cur[2]
            if text == "-" or text.startswith("- "):
                break
            colon = _find_mapping_colon(text)
            if colon == -1:
                break
            key = _parse_key(text[:colon], lineno, self.duplicates)
            if key in seen and key not in self.duplicates:
                self.duplicates.append(key)
            seen.add(key)
            rest = text[colon + 1:].strip()
            self.pos += 1
            if rest != "":
                result[key] = parse_inline(rest, self.duplicates, lineno)
            else:
                nxt = self.peek()
                if nxt is not None and nxt[0] > indent:
                    result[key] = self.node(nxt[0])
                elif nxt is not None and nxt[0] == indent and (nxt[1] == "-" or nxt[1].startswith("- ")):
                    result[key] = self.sequence(indent)
                else:
                    result[key] = None
        return result

    def sequence(self, indent):
        result = []
        while True:
            cur = self.peek()
            if cur is None or cur[0] != indent:
                break
            text, lineno = cur[1], cur[2]
            if not (text == "-" or text.startswith("- ")):
                break
            after = text[1:].strip()
            if after == "":
                self.pos += 1
                nxt = self.peek()
                if nxt is not None and nxt[0] > indent:
                    result.append(self.node(nxt[0]))
                else:
                    result.append(None)
            elif after == "-" or after.startswith("- ") or _find_mapping_colon(after) != -1:
                offset = len(text) - len(text[1:].lstrip()) + 1
                # Rewrite current line as a block at virtual indent.
                self.lines[self.pos] = [indent + 2, after, lineno]
                result.append(self.node(indent + 2))
            else:
                self.pos += 1
                result.append(parse_inline(after, self.duplicates, lineno))
                nxt = self.peek()
                if nxt is not None and nxt[0] > indent:
                    raise YamlError("line %d: bad indentation" % nxt[2])
        return result


def parse_yaml(text):
    if text is None:
        text = ""
    if not isinstance(text, str):
        text = str(text)
    text = text.lstrip("\ufeff")
    lines = []
    for n, raw in enumerate(text.splitlines(), start=1):
        if "\t" in raw[:len(raw) - len(raw.lstrip())]:
            raise YamlError("line %d: tab indentation" % n)
        stripped = _strip_comment(raw).rstrip()
        if stripped.strip() == "":
            continue
        content = stripped.strip()
        if content in ("---", "..."):
            continue
        if content.startswith("%..."):
            raise YamlError("line %d: unsupported directive" % n)
        indent = len(stripped) - len(stripped.lstrip(" "))
        lines.append([indent, content, n])
    parser = BlockParser(lines)
    try:
        value = parser.parse()
    except YamlError:
        raise
    except Exception as exc:
        raise YamlError("line 0: %s" % type(exc).__name__)
    return value, sorted(parser.duplicates)


def lint_text(text):
    try:
        value, duplicates = parse_yaml(text)
    except YamlError as exc:
        return ["parse: invalid YAML (" + str(exc) + ")"], None
    problems = ["duplicate-key: '%s'" % k for k in duplicates]
    return sorted(problems), top_level_type(value)


def check_text(text):
    problems, top_type = lint_text(text)
    return {"ok": not problems, "problems": problems, "top_level_type": top_type}


def scan_dir(root):
    root = Path(root)
    paths = sorted(p for p in list(root.rglob("*.yaml")) + list(root.rglob("*.yml"))
                   if p.is_file() and "__pycache__" not in p.parts)
    files = []
    total_problems = 0
    with_problems = 0
    for path in paths:
        rel = str(path.relative_to(root))
        try:
            text = path.read_text(encoding="utf-8-sig")
        except Exception as exc:
            entry = {"file": rel, "ok": False,
                     "problems": ["file: unreadable file " + type(exc).__name__],
                     "top_level_type": None}
        else:
            result = check_text(text)
            entry = {"file": rel, "ok": result["ok"],
                     "problems": result["problems"],
                     "top_level_type": result["top_level_type"]}
        files.append(entry)
        total_problems += len(entry["problems"])
        if entry["problems"]:
            with_problems += 1
    return {"files": files, "totals": {
        "files": len(files), "files_with_problems": with_problems,
        "problems": total_problems, "clean": len(files) - with_problems}}


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    json_mode = "--json" in args
    args = [a for a in args if a != "--json"]
    if not args or len(args) > 1 or any(a.startswith("-") for a in args):
        print("usage: yaml_check.py [--json] <dir>", file=sys.stderr)
        return 2
    root = Path(args[0])
    if not root.is_dir():
        print("error: missing directory %s" % args[0], file=sys.stderr)
        return 1
    result = scan_dir(root)
    if json_mode:
        print(json.dumps(result, sort_keys=True, indent=2))
    else:
        for entry in result["files"]:
            if entry["ok"]:
                print("%s: ok top_level_type=%s" % (entry["file"], entry["top_level_type"]))
            else:
                print("%s: %s" % (entry["file"], "; ".join(entry["problems"])))
        t = result["totals"]
        print("yaml_check: files=%d clean=%d files_with_problems=%d problems=%d" % (t["files"], t["clean"], t["files_with_problems"], t["problems"]))
    return 0 if result["totals"]["problems"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
