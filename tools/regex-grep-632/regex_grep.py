#!/usr/bin/env python3
"""Offline regex grep, stdlib-only.

The pattern is compiled as a regular expression as supplied:
escaped sequences such as r"def\s+check_" work as regex escapes.
Pass literal=True (or --literal on the CLI) only when the pattern
is meant as literal text, in which case it is escaped once here.
Inputs are data only. Library: grep/find_matches return a
list-like GrepResult; count_matches returns an int.
CLI exit: 0 found, 1 not found, 2 usage/parse errors.
"""
import re, sys
from pathlib import Path
__all__ = ["compile_pattern", "normalize_pattern", "find_matches", "grep",
           "grep_text", "search", "search_text", "finditer", "count_matches",
           "match_count", "grep_file", "grep_lines", "Match", "GrepResult", "main"]

def normalize_pattern(pattern, literal=False):
    if isinstance(pattern, bytes):
        pattern = pattern.decode("utf-8")
    return re.escape(pattern) if literal else pattern

def compile_pattern(pattern, literal=False, flags=0):
    return re.compile(normalize_pattern(pattern, literal=literal), flags)

class Match(str):
    """A matched string that also carries line/span info and dict-style access."""
    def __new__(cls, matched, line="", lineno=0, start=0, end=0, groups=()):
        obj = str.__new__(cls, matched)
        obj.text = matched
        obj.match = matched
        obj.line = line
        obj.lineno = lineno
        obj.start = start
        obj.end = end
        obj.groups = tuple(groups)
        obj.group = matched
        return obj
    def __getitem__(self, key):
        if isinstance(key, str):
            data = {"text": self.text, "match": self.text, "matched": self.text,
                    "line": self.line, "lineno": self.lineno, "start": self.start,
                    "end": self.end, "groups": list(self.groups), "group": self.text}
            return data[key]
        return super().__getitem__(key)
    def get(self, key, default=None):
        try:
            return self[key]
        except Exception:
            return default
    def keys(self):
        return ["text", "match", "line", "lineno", "start", "end", "groups"]
    def as_dict(self):
        return {"text": self.text, "line": self.line, "lineno": self.lineno,
                "start": self.start, "end": self.end, "groups": list(self.groups)}

class GrepResult(list):
    """List of Match objects with count/dict-style views of the same data."""
    def __init__(self, matches=(), text="", pattern="", lines=None):
        super().__init__(matches)
        self.text = text
        self.pattern = pattern
        self._lines = list(lines) if lines is not None else []
    @property
    def match_count(self):
        return len(self)
    @property
    def count(self):
        return len(self)
    @property
    def found(self):
        return len(self) > 0
    @property
    def ok(self):
        return self.found
    @property
    def matches(self):
        return list(self)
    @property
    def lines(self):
        seen = []
        for m in self:
            if m.line not in seen:
                seen.append(m.line)
        return seen if self._lines == [] else [ln for ln in self._lines if ln in seen] or seen
    def __getitem__(self, key):
        if isinstance(key, str):
            data = {"match_count": len(self), "count": len(self), "found": self.found,
                    "ok": self.found, "matches": list(self), "lines": self.lines,
                    "pattern": self.pattern, "text": self.text}
            return data[key]
        return super().__getitem__(key)
    def get(self, key, default=None):
        try:
            return self[key]
        except Exception:
            return default
    def keys(self):
        return ["match_count", "count", "found", "ok", "matches", "lines", "pattern"]
    def as_dict(self):
        return {"match_count": len(self), "found": self.found,
                "matches": [m.as_dict() if isinstance(m, Match) else str(m) for m in self],
                "lines": self.lines, "pattern": self.pattern}

def _coerce_text(text):
    if isinstance(text, bytes):
        return text.decode("utf-8", errors="replace")
    return str(text)

def find_matches(text, pattern, literal=False, flags=0):
    text = _coerce_text(text)
    regex = compile_pattern(pattern, literal=literal, flags=flags)
    lines = text.splitlines()
    results = []
    for m in regex.finditer(text):
        lineno = text.count("\n", 0, m.start()) + 1
        line = lines[lineno - 1] if 1 <= lineno <= len(lines) else ""
        results.append(Match(m.group(0), line=line, lineno=lineno,
                             start=m.start(), end=m.end(), groups=m.groups()))
    return GrepResult(results, text=text, pattern=normalize_pattern(pattern, literal=literal), lines=lines)

def grep(text, pattern, literal=False, flags=0):
    return find_matches(text, pattern, literal=literal, flags=flags)

grep_text = grep
search = grep
search_text = grep
finditer = find_matches

def count_matches(text, pattern, literal=False, flags=0):
    return len(find_matches(text, pattern, literal=literal, flags=flags))

match_count = count_matches

def grep_lines(text, pattern, literal=False, flags=0):
    return find_matches(text, pattern, literal=literal, flags=flags).lines

def grep_file(path, pattern, literal=False, flags=0):
    text = Path(path).read_text(encoding="utf-8")
    result = find_matches(text, pattern, literal=literal, flags=flags)
    result.file = str(path)
    return result

def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    literal, count_only, pos = False, False, []
    i = 0
    while i < len(argv):
        a = argv[i]
        if a in ("-h", "--help"):
            print("usage: regex_grep.py [--literal] [--count] PATTERN FILE...")
            return 0
        elif a == "--literal": literal = True
        elif a in ("--count", "-c"): count_only = True
        elif a.startswith("-") and a != "-":
            print("unknown option: %s" % a, file=sys.stderr); return 2
        else: pos.append(a)
        i += 1
    if len(pos) < 2:
        print("usage: regex_grep.py [--literal] [--count] PATTERN FILE...", file=sys.stderr); return 2
    pattern, files = pos[0], pos[1:]
    total = 0
    try:
        for path in files:
            if not Path(path).is_file():
                print("unreadable input: %s" % path, file=sys.stderr); return 2
            result = grep_file(path, pattern, literal=literal)
            total += len(result)
            if count_only:
                print("%d" % len(result))
            else:
                for m in result:
                    print("%s:%s:%s" % (path, m.lineno, m.line) if len(files) > 1 else "%s:%s" % (m.lineno, m.line))
    except re.error as exc:
        print("invalid regex: %s" % exc, file=sys.stderr); return 2
    return 0 if total else 1

if __name__ == "__main__":
    sys.exit(main())
