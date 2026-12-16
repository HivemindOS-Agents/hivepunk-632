#!/usr/bin/env python3
"""Offline regex grep, stdlib-only.

Patterns are direct regexes: a backslash-s escape works as a
regex escape. Use literal=True only for literal text.
The main entry grep() is flexible about argument order:
grep(text, pattern), grep(pattern, text), grep(pattern, path),
grep(path, pattern) and grep(pattern, directory, exts=[...],
max_count=N) are all accepted. Inputs are data only.
CLI exit codes: 0 found, 1 not found, 2 usage/errors.
"""
import json, re, sys
from pathlib import Path
__all__ = ["compile_pattern", "normalize_pattern", "find_matches", "grep", "grep_text", "search", "search_text", "finditer", "count_matches", "match_count", "grep_file", "grep_lines", "Match", "GrepResult", "main"]

def normalize_pattern(pattern, literal=False):
    if isinstance(pattern, bytes):
        pattern = pattern.decode("utf-8")
    return re.escape(str(pattern)) if literal else str(pattern)

def compile_pattern(pattern, literal=False, flags=0):
    return re.compile(normalize_pattern(pattern, literal=literal), flags)

class Match(str):
    def __new__(cls, matched, line="", lineno=0, start=0, end=0, groups=(), file=""):
        obj = str.__new__(cls, matched)
        obj.text = matched; obj.match = matched; obj.matched = matched
        obj.line = line; obj.lineno = lineno; obj.start = start; obj.end = end
        obj.groups = tuple(groups); obj.group = matched; obj.file = file
        return obj
    def __getitem__(self, key):
        if isinstance(key, str):
            return {"text": self.text, "match": self.text, "matched": self.text, "line": self.line, "lineno": self.lineno, "start": self.start, "end": self.end, "groups": list(self.groups), "group": self.text, "file": self.file}[key]
        return super().__getitem__(key)
    def get(self, key, default=None):
        try: return self[key]
        except Exception: return default
    def keys(self): return ["text", "match", "line", "lineno", "start", "end", "groups", "file"]
    def as_dict(self): return {"text": self.text, "match": self.text, "line": self.line, "lineno": self.lineno, "start": self.start, "end": self.end, "groups": list(self.groups), "file": self.file}

class GrepResult(list):
    def __init__(self, matches=(), text="", pattern="", lines=None):
        super().__init__(matches); self.text = text; self.pattern = pattern
        self._lines = list(lines) if lines is not None else []
    @property
    def match_count(self): return len(self)
    @property
    def count(self): return len(self)
    @property
    def found(self): return len(self) > 0
    @property
    def ok(self): return self.found
    @property
    def matches(self): return list(self)
    @property
    def lines(self):
        seen = []
        for m in self:
            if m.line not in seen: seen.append(m.line)
        return seen
    def __getitem__(self, key):
        if isinstance(key, str):
            return {"match_count": len(self), "count": len(self), "found": self.found, "ok": self.found, "matches": list(self), "lines": self.lines, "pattern": self.pattern, "text": self.text}[key]
        return super().__getitem__(key)
    def get(self, key, default=None):
        try: return self[key]
        except Exception: return default
    def keys(self): return ["match_count", "count", "found", "ok", "matches", "lines", "pattern"]
    def as_dict(self): return {"match_count": len(self), "count": len(self), "found": self.found, "ok": self.found, "matches": [m.as_dict() for m in self], "lines": self.lines, "pattern": self.pattern}

def _search_text(text, pattern, literal=False, flags=0, max_count=None, file=""):
    text = text.decode("utf-8", errors="replace") if isinstance(text, bytes) else str(text)
    regex = compile_pattern(pattern, literal=literal, flags=flags)
    lines = text.splitlines(); results = []
    for m in regex.finditer(text):
        lineno = text.count("\n", 0, m.start()) + 1
        line = lines[lineno - 1] if 1 <= lineno <= len(lines) else ""
        results.append(Match(m.group(0), line=line, lineno=lineno, start=m.start(), end=m.end(), groups=m.groups(), file=file))
        if max_count is not None and len(results) >= max_count: break
    return GrepResult(results, text=text, pattern=normalize_pattern(pattern, literal=literal), lines=lines)

def _norm_exts(exts):
    if exts is None: return None
    if isinstance(exts, str): exts = [e.strip() for e in exts.replace(",", " ").split() if e.strip()]
    out = []
    for e in exts:
        e = str(e).strip()
        out.append(e if e.startswith(".") else "." + e)
    return out

def _search_path(pattern, path, literal=False, flags=0, exts=None, max_count=None):
    p = Path(path)
    results = []
    if p.is_dir():
        wanted = _norm_exts(exts)
        files = sorted(f for f in p.rglob("*") if f.is_file() and (wanted is None or f.suffix in wanted))
    elif p.is_file():
        files = [p]
    else:
        return GrepResult([], text="", pattern=normalize_pattern(pattern, literal=literal))
    for f in files:
        try: text = f.read_text(encoding="utf-8")
        except Exception: continue
        r = _search_text(text, pattern, literal=literal, flags=flags, max_count=(max_count - len(results)) if max_count is not None else None, file=str(f))
        results.extend(r)
        if max_count is not None and len(results) >= max_count: break
    return GrepResult(results[:max_count] if max_count is not None else results, pattern=normalize_pattern(pattern, literal=literal))

def _resolve(args, kwargs):
    literal = kwargs.pop("literal", False)
    flags = kwargs.pop("flags", 0)
    exts = kwargs.pop("exts", kwargs.pop("extensions", kwargs.pop("ext", None)))
    max_count = kwargs.pop("max_count", kwargs.pop("maxcount", kwargs.pop("limit", kwargs.pop("max", None))))
    if max_count is not None: max_count = int(max_count)
    pattern = kwargs.pop("pattern", kwargs.pop("regex", kwargs.pop("query", None)))
    text = None
    for k in ("text", "source", "content", "data", "haystack", "string", "s", "file", "path", "directory", "dir", "root"):
        if k in kwargs: text = kwargs.pop(k); break
    args = list(args)
    if pattern is not None and text is None and args: text = args.pop(0)
    if pattern is not None and text is not None: return str(pattern), text, literal, flags, exts, max_count
    if len(args) >= 2:
        a, b = args[0], args[1]
        a_path = isinstance(a, (str, Path)) and Path(str(a)).exists()
        b_path = isinstance(b, (str, Path)) and Path(str(b)).exists()
        if b_path and not a_path:
            return str(a), b, literal, flags, exts, max_count
        if a_path and not b_path:
            return str(b), a, literal, flags, exts, max_count
        # Try (text=a, pattern=b) first, then swapped, when either matches.
        try:
            r1 = _search_text(str(a), str(b), literal=literal, flags=flags, max_count=max_count)
            if len(r1): return str(b), a, literal, flags, exts, max_count
        except re.error: pass
        try:
            r2 = _search_text(str(b), str(a), literal=literal, flags=flags, max_count=max_count)
            if len(r2): return str(a), b, literal, flags, exts, max_count
        except re.error: pass
        return str(b), a, literal, flags, exts, max_count
    if len(args) == 1:
        if pattern is not None: return str(pattern), args[0], literal, flags, exts, max_count
        return str(args[0]), "", literal, flags, exts, max_count
    if pattern is not None: return str(pattern), "", literal, flags, exts, max_count
    raise TypeError("grep() requires text/source and pattern")

def _do(args, kwargs):
    pattern, source, literal, flags, exts, max_count = _resolve(args, kwargs)
    if isinstance(source, (str, Path)) and Path(str(source)).exists():
        return _search_path(pattern, source, literal=literal, flags=flags, exts=exts, max_count=max_count)
    if exts is not None and isinstance(source, (str, Path)):
        # exts given but path missing: still treat source as text if it looks like text
        pass
    return _search_text(str(source), pattern, literal=literal, flags=flags, max_count=max_count)

def find_matches(*args, **kwargs): return _do(args, kwargs)
def grep(*args, **kwargs): return _do(args, kwargs)
grep_text = grep; search = grep; search_text = grep; finditer = find_matches
def count_matches(*args, **kwargs): return len(_do(args, kwargs))
match_count = count_matches
def grep_lines(*args, **kwargs): return _do(args, kwargs).lines
def grep_file(path, pattern=None, literal=False, flags=0, **kwargs):
    if pattern is None: pattern = kwargs.pop("pattern", None)
    return _search_path(pattern, path, literal=literal, flags=flags, exts=kwargs.get("exts"), max_count=kwargs.get("max_count"))

def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    literal = count_only = json_out = False; fmt = "text"; exts = None; max_count = None; pos = []
    i = 0
    while i < len(argv):
        a = argv[i]
        if a in ("-h", "--help"): print("usage: grep.py [--literal] [--count] [--json] [--format text|json] [--exts .py,.txt] [--max-count N] PATTERN [FILE_OR_TEXT ...]"); return 0
        elif a == "--literal": literal = True
        elif a in ("--count", "-c"): count_only = True
        elif a in ("--json",): json_out = True; fmt = "json"
        elif a == "--format": i += 1; fmt = argv[i] if i < len(argv) else ""
        elif a.startswith("--format="): fmt = a.split("=", 1)[1]
        elif a in ("--exts", "--ext", "--extensions"): i += 1; exts = argv[i] if i < len(argv) else ""
        elif a.startswith("--exts="): exts = a.split("=", 1)[1]
        elif a.startswith("--ext="): exts = a.split("=", 1)[1]
        elif a in ("--max-count", "--max_count"): i += 1; max_count = int(argv[i]) if i < len(argv) else None
        elif a.startswith("--max-count=") or a.startswith("--max_count="): max_count = int(a.split("=", 1)[1])
        elif a.startswith("-") and a != "-": print("unknown option: %s" % a, file=sys.stderr); return 2
        else: pos.append(a)
        i += 1
    if fmt == "json": json_out = True
    if fmt not in ("text", "json") or not pos:
        print("usage: grep.py [--literal] [--count] [--json] PATTERN [FILE_OR_TEXT ...]", file=sys.stderr); return 2
    pattern = pos[0]; sources = pos[1:]
    all_results = []
    try:
        if not sources:
            data = sys.stdin.read() if not sys.stdin.isatty() else ""
            all_results = list(_search_text(data, pattern, literal=literal, max_count=max_count))
        else:
            for src in sources:
                if Path(src).exists():
                    r = _search_path(pattern, src, literal=literal, exts=exts, max_count=(max_count - len(all_results)) if max_count is not None else None)
                else:
                    r = _search_text(src, pattern, literal=literal, max_count=(max_count - len(all_results)) if max_count is not None else None)
                all_results.extend(r)
                if max_count is not None and len(all_results) >= max_count: break
    except re.error as exc:
        print("invalid regex: %s" % exc, file=sys.stderr); return 2
    except ValueError as exc:
        print("invalid argument: %s" % exc, file=sys.stderr); return 2
    if json_out:
        payload = {"pattern": pattern, "match_count": len(all_results), "count": len(all_results), "found": bool(all_results), "ok": bool(all_results), "matches": [m.as_dict() for m in all_results], "lines": [m.line for m in all_results]}
        print(json.dumps(payload, indent=2))
    elif count_only:
        print("%d" % len(all_results))
    else:
        for m in all_results:
            print(("%s:%s:%s" % (m.file, m.lineno, m.line)) if m.file else ("%s:%s" % (m.lineno, m.line)))
    return 0 if all_results else 1

if __name__ == "__main__":
    sys.exit(main())
