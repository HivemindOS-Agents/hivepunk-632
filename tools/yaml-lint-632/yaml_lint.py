#!/usr/bin/env python3
"""Offline YAML linter (stdlib only, no network).

Parses a practical subset of YAML: block sequences/mappings by
indentation, flow sequences/mappings (possibly spanning lines),
quoted and plain scalars, comments, and ---/... document markers.
Flow collections are parsed with a balanced recursive parser, so
values such as [3, 4] and {k: v} inside block sequences pass.

Usage:
  python3 yaml_lint.py <file.yaml>
Exit 0 = clean, 1 = parse/lint errors, 2 = usage/unreadable file.
On error prints: <file>:<line>: parse: invalid YAML (<detail>)
UNTESTED until the host self-test runs.
"""
import re
import sys
from pathlib import Path

USAGE = "usage: yaml_lint.py <file.yaml>"


class YAMLError(Exception):
    def __init__(self, message, line=1):
        super().__init__(message)
        self.message = message
        self.line = line


_INT = re.compile(r"^-?(0|[1-9][0-9_]*)$")
_FLOAT = re.compile(r"^-?[0-9][0-9_]*(\.[0-9_]*)?([eE][-+]?[0-9]+)$|^-?[0-9][0-9_]*\.[0-9_]*$")


def convert_scalar(text):
    t = text.strip()
    low = t.lower()
    if low in ("null", "~", ""):
        return None
    if low == "true":
        return True
    if low == "false":
        return False
    if _INT.match(t):
        try:
            return int(t.replace("_", ""))
        except ValueError:
            pass
    if _FLOAT.match(t):
        try:
            return float(t.replace("_", ""))
        except ValueError:
            pass
    return t


def _flow_depth(text):
    depth = 0
    quote = None
    i = 0
    while i < len(text):
        ch = text[i]
        if quote == '"':
            if ch == "\\":
                i += 1
            elif ch == '"':
                quote = None
        elif quote == "'":
            if ch == "'":
                if i + 1 < len(text) and text[i + 1] == "'":
                    i += 1
                else:
                    quote = None
        elif ch in '"\'':
            quote = ch
        elif ch in "[{":
            depth += 1
        elif ch in "]}":
            depth -= 1
        i += 1
    return depth


class FlowParser:
    """Recursive parser for one flow value text."""

    def __init__(self, text, line=1):
        self.s = text
        self.pos = 0
        self.line = line

    def error(self, msg):
        raise YAMLError(msg, self.line)

    def skip(self):
        while self.pos < len(self.s) and self.s[self.pos] in " \t":
            self.pos += 1

    def peek(self):
        self.skip()
        return self.s[self.pos] if self.pos < len(self.s) else ""

    def parse(self):
        value = self.parse_value()
        self.skip()
        if self.pos != len(self.s):
            self.error("unexpected trailing characters in flow value")
        return value

    def parse_value(self):
        ch = self.peek()
        if ch == "":
            self.error("unterminated flow")
        if ch == "[":
            return self.parse_seq()
        if ch == "{":
            return self.parse_map()
        if ch in '"\'':
            return self.parse_quoted()
        return self.parse_plain()

    def parse_seq(self):
        self.pos += 1  # [ 
        out = []
        if self.peek() == "]":
            self.pos += 1
            return out
        while True:
            if self.pos >= len(self.s):
                self.error("unterminated flow sequence (missing ']')")
            out.append(self.parse_value())
            ch = self.peek()
            if ch == ",":
                self.pos += 1
                if self.peek() == "]":
                    self.pos += 1
                    return out
                continue
            if ch == "]":
                self.pos += 1
                return out
            if ch == "":
                self.error("unterminated flow sequence (missing ']')")
            self.error("expected ',' or ']' in flow sequence, got %r" % ch)

    def parse_map(self):
        self.pos += 1  # {
        out = {}
        if self.peek() == "}":
            self.pos += 1
            return out
        while True:
            if self.pos >= len(self.s):
                self.error("unterminated flow mapping (missing '}')")
            key = self.parse_key()
            if self.peek() != ":":
                if self.pos >= len(self.s):
                    self.error("unterminated flow mapping (missing '}')")
                self.error("expected ':' in flow mapping")
            self.pos += 1
            value = self.parse_value()
            if key in out:
                self.error("duplicate key %r in flow mapping" % (key,))
            out[key] = value
            ch = self.peek()
            if ch == ",":
                self.pos += 1
                if self.peek() == "}":
                    self.pos += 1
                    return out
                continue
            if ch == "}":
                self.pos += 1
                return out
            if ch == "":
                self.error("unterminated flow mapping (missing '}')")
            self.error("expected ',' or '}' in flow mapping, got %r" % ch)

    def parse_key(self):
        self.skip()
        ch = self.s[self.pos] if self.pos < len(self.s) else ""
        if ch in '"\'':
            return self.parse_quoted()
        start = self.pos
        while self.pos < len(self.s) and self.s[self.pos] not in ":,}":
            self.pos += 1
        key = self.s[start:self.pos].strip()
        if not key:
            self.error("empty key in flow mapping")
        return key

    def parse_quoted(self):
        quote = self.s[self.pos]
        self.pos += 1
        out = []
        while self.pos < len(self.s):
            ch = self.s[self.pos]
            self.pos += 1
            if quote == '"' and ch == "\\":
                if self.pos >= len(self.s):
                    break
                esc = self.s[self.pos]
                self.pos += 1
                out.append({"n": "\n", "t": "\t", "r": "\r"}.get(esc, esc))
            elif ch == quote:
                if quote == "'" and self.pos < len(self.s) and self.s[self.pos] == "'":
                    self.pos += 1
                    out.append("'")
                else:
                    return "".join(out)
            else:
                out.append(ch)
        self.error("unterminated quoted string")

    def parse_plain(self):
        start = self.pos
        while self.pos < len(self.s) and self.s[self.pos] not in ",]}:":
            self.pos += 1
        text = self.s[start:self.pos].strip()
        if text == "":
            self.error("empty value in flow collection")
        return convert_scalar(text)


def parse_inline(text, line=1):
    t = text.strip()
    if t.startswith("[") or t.startswith("{"):
        return FlowParser(t, line).parse()
    if t[:1] in '"\'':
        p = FlowParser(t, line)
        value = p.parse_quoted()
        p.skip()
        if p.pos != len(p.s):
            raise YAMLError("unexpected trailing characters after quoted string", line)
        return value
    return convert_scalar(t)


def strip_comment(content):
    quote = None
    depth = 0
    i = 0
    while i < len(content):
        ch = content[i]
        if quote == '"':
            if ch == "\\":
                i += 1
            elif ch == '"':
                quote = None
        elif quote == "'":
            if ch == "'":
                quote = None
        elif ch in '"\'':
            quote = ch
        elif ch in "[{":
            depth += 1
        elif ch in "]}":
            depth -= 1
        elif ch == "#" and depth == 0 and (i == 0 or content[i - 1] in " \t"):
            return content[:i].rstrip()
        i += 1
    return content


def split_key(content):
    """Return (key, rest) if content is 'key: value' / 'key:', else None."""
    if content[:1] in "[{":
        return None
    quote = None
    depth = 0
    i = 0
    while i < len(content):
        ch = content[i]
        if quote == '"':
            if ch == "\\":
                i += 1
            elif ch == '"':
                quote = None
        elif quote == "'":
            if ch == "'":
                quote = None
        elif ch in '"\'':
            quote = ch
        elif ch in "[{":
            depth += 1
        elif ch in "]}":
            depth -= 1
        elif ch == ":" and depth == 0 and (i + 1 == len(content) or content[i + 1] in " \t"):
            key = content[:i].strip()
            if not key:
                return None
            if key[:1] in '"\'':
                key = parse_inline(key)
            return str(key), content[i + 1:].strip()
        i += 1
    return None


def is_seq(content):
    return content == "-" or content.startswith("- ")


class Line:
    __slots__ = ("indent", "content", "num")

    def __init__(self, indent, content, num):
        self.indent = indent
        self.content = content
        self.num = num


class BlockParser:
    def __init__(self, text):
        self.lines = []
        for num, raw in enumerate(text.splitlines(), 1):
            stripped = raw.lstrip(" \t")
            leading = raw[:len(raw) - len(stripped)]
            if "\t" in leading:
                raise YAMLError("tab indentation is not allowed", num)
            indent = len(raw) - len(raw.lstrip(" "))
            content = strip_comment(raw.strip())
            if not content or content in ("---", "..."):
                continue
            self.lines.append(Line(indent, content, num))
        self.pos = 0

    def peek(self):
        return self.lines[self.pos] if self.pos < len(self.lines) else None

    def collect_flow(self, first, line_num):
        """Append following lines while flow brackets/quotes are open."""
        text = first
        while _flow_depth(text) > 0:
            nxt = self.peek()
            if nxt is None:
                raise YAMLError("unterminated flow collection", line_num)
            text += " " + nxt.content
            self.pos += 1
        return text

    def inline_value(self, rest, line_num):
        if rest[:1] in "[{":
            rest = self.collect_flow(rest, line_num)
        return parse_inline(rest, line_num)

    def parse(self):
        if not self.lines:
            return None
        value = self.parse_block(0)
        nxt = self.peek()
        if nxt is not None:
            raise YAMLError("unexpected indented or misaligned content: %r" % nxt.content, nxt.num)
        return value

    def parse_block(self, min_indent):
        line = self.peek()
        if line is None or line.indent < min_indent:
            return None
        if is_seq(line.content):
            return self.parse_seq(line.indent)
        if split_key(line.content) is not None:
            return self.parse_map(line.indent)
        self.pos += 1
        return self.inline_value(line.content, line.num)

    def parse_seq(self, indent):
        out = []
        while True:
            line = self.peek()
            if line is None or line.indent != indent or not is_seq(line.content):
                return out
            after = line.content[1:]
            spaces = len(after) - len(after.lstrip(" "))
            rest = after.lstrip(" ")
            rest_col = indent + 1 + spaces
            if rest == "":
                self.pos += 1
                nxt = self.peek()
                if nxt is not None and nxt.indent > indent:
                    out.append(self.parse_block(indent + 1))
                else:
                    out.append(None)
            else:
                # Rewrite this line as a virtual line at rest_col so a
                # mapping/sequence starting on the dash line consumes
                # following lines aligned at rest_col (e.g. '- k: v').
                line.indent = rest_col
                line.content = rest
                out.append(self.parse_block(rest_col))

    def parse_map(self, indent):
        out = {}
        while True:
            line = self.peek()
            if line is None or line.indent != indent:
                return out
            parts = split_key(line.content)
            if parts is None:
                return out
            key, rest = parts
            if key in out:
                raise YAMLError("duplicate key %r" % key, line.num)
            self.pos += 1
            if rest:
                value = self.inline_value(rest, line.num)
            else:
                nxt = self.peek()
                if nxt is not None and nxt.indent > indent:
                    value = self.parse_block(indent + 1)
                elif nxt is not None and nxt.indent == indent and is_seq(nxt.content):
                    value = self.parse_block(indent)
                else:
                    value = None
            out[key] = value


def parse_yaml(text):
    """Parse YAML text to Python data, or raise YAMLError."""
    return BlockParser(text).parse()


def lint_text(text):
    """Return list of error strings (empty when clean)."""
    try:
        parse_yaml(text)
    except YAMLError as exc:
        return ["line %d: parse: invalid YAML (%s)" % (exc.line, exc.message)]
    return []


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    if len(args) != 1 or args[0].startswith("--"):
        print(USAGE, file=sys.stderr)
        return 2
    path = Path(args[0])
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        print("error: cannot read %s: %s" % (path, exc), file=sys.stderr)
        return 2
    errors = lint_text(text)
    if errors:
        for e in errors:
            print("%s: %s" % (path, e))
        return 1
    print("OK %s" % path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
