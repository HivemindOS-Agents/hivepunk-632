#!/usr/bin/env python3
"""Offline stdlib YAML-subset parser/linter.
Fix (prior): top-level block sequences mixing plain scalars, flow sequences
and flow mappings parse as valid; flow items are closed per-item
(multiline accumulation only while brackets are unbalanced).
This step: --format json emits [{file, ok, errors}, ...] per input,
exit codes unchanged (0 valid / 1 invalid / 2 usage or IO)."""
import json, re, sys

class YamlError(ValueError):
    def __init__(self, msg, line=1, col=1):
        super().__init__(f"{msg} at {line}:{col}")
        self.msg, self.line, self.col = msg, line, col

def _strip_comment(s):
    q = None; i = 0
    while i < len(s):
        c = s[i]
        if q:
            if c == q:
                if q == "'" and i+1 < len(s) and s[i+1] == "'": i += 2; continue
                q = None
            elif q == '"' and c == '\\': i += 1
        elif c in "'\"": q = c
        elif c == '#' and (i == 0 or s[i-1] in ' \t'): return s[:i].rstrip()
        i += 1
    return s.rstrip()

def _balance(s):
    depth = 0; q = None; i = 0
    while i < len(s):
        c = s[i]
        if q:
            if c == q:
                if q == "'" and i+1 < len(s) and s[i+1] == "'": i += 2; continue
                q = None
            elif q == '"' and c == '\\': i += 1
        elif c in "'\"": q = c
        elif c in '[{': depth += 1
        elif c in ']}': depth -= 1
        i += 1
    return depth

def _split_top(s, line=1):
    parts, depth, q, start, i = [], 0, None, 0, 0
    while i < len(s):
        c = s[i]
        if q:
            if c == q:
                if q == "'" and i+1 < len(s) and s[i+1] == "'": i += 2; continue
                q = None
            elif q == '"' and c == '\\': i += 1
        elif c in "'\"": q = c
        elif c in '[{': depth += 1
        elif c in ']}':
            depth -= 1
            if depth < 0: raise YamlError('unmatched closing bracket', line, i+1)
        elif c == ',' and depth == 0:
            parts.append(s[start:i]); start = i+1
        i += 1
    if q: raise YamlError('unterminated quoted string', line, len(s))
    if depth != 0: raise YamlError('unterminated flow collection', line, len(s)+1)
    parts.append(s[start:])
    return parts

def _find_colon(s):
    depth, q, i = 0, None, 0
    while i < len(s):
        c = s[i]
        if q:
            if c == q: q = None
            elif q == '"' and c == '\\': i += 1
        elif c in "'\"": q = c
        elif c in '[{': depth += 1
        elif c in ']}': depth -= 1
        elif c == ':' and depth == 0 and (i+1 == len(s) or s[i+1] in ' \t'): return i
        i += 1
    return -1

class Parser:
    def __init__(self, text):
        self.raw = text.splitlines(); self.lines = []; self.anchors = {}
        for n, raw in enumerate(self.raw, 1):
            if '\t' in raw[:len(raw)-len(raw.lstrip())]: raise YamlError('tab indentation', n, 1)
            stripped = raw.strip()
            if stripped in ('', '---', '...') or stripped.startswith('%'):
                continue
            content = _strip_comment(raw)
            if not content.strip(): continue
            if content.strip() in ('---', '...'): continue
            indent = len(content) - len(content.lstrip(' '))
            self.lines.append({'indent': indent, 'text': content.strip(), 'line': n})
        self.i = 0
    def peek(self): return self.lines[self.i] if self.i < len(self.lines) else None
    def parse(self):
        if not self.lines: return None
        v = self.parse_block(self.lines[0]['indent'])
        if self.i < len(self.lines):
            l = self.lines[self.i]; raise YamlError('unexpected content', l['line'], l['indent']+1)
        return v
    def collect_flow(self, first, line):
        s = first
        while _balance(s) > 0:
            nxt = self.peek()
            if nxt is None: raise YamlError('unterminated flow collection', line, len(s)+1)
            self.i += 1; s += ' ' + nxt['text']
        if _balance(s) < 0: raise YamlError('unmatched closing bracket', line, len(s))
        return s
    def parse_block(self, indent):
        cur = self.peek()
        if cur is None: return None
        if cur['indent'] < indent: return None
        t = cur['text']
        if t == '-' or t.startswith('- '): return self.parse_seq(indent)
        if _find_colon(t) >= 0 and not t.startswith(('[', '{', '"', "'")): return self.parse_map(indent)
        self.i += 1
        if t[0] in '[{': t = self.collect_flow(t, cur['line'])
        return self.flow_or_scalar(t, cur['line'])
    def parse_seq(self, indent):
        out = []
        while True:
            cur = self.peek()
            if cur is None or cur['indent'] != indent or not (cur['text'] == '-' or cur['text'].startswith('- ')): break
            line, rest = cur['line'], cur['text'][1:].lstrip()
            self.i += 1
            if rest == '':
                nxt = self.peek()
                out.append(self.parse_block(nxt['indent']) if nxt and nxt['indent'] > indent else None); continue
            if _find_colon(rest) >= 0 and not rest.startswith(('[', '{', '"', "'")):
                vindent = indent + (len(cur['text']) - len(rest))
                self.lines.insert(self.i, {'indent': vindent, 'text': rest, 'line': line})
                out.append(self.parse_map(vindent)); continue
            if rest == '-' or rest.startswith('- '):
                vindent = indent + (len(cur['text']) - len(rest))
                self.lines.insert(self.i, {'indent': vindent, 'text': rest, 'line': line})
                out.append(self.parse_seq(vindent)); continue
            if rest[0] in '[{':
                rest = self.collect_flow(rest, line)
            out.append(self.flow_or_scalar(rest, line))
        return out
    def parse_map(self, indent):
        out = {}
        while True:
            cur = self.peek()
            if cur is None or cur['indent'] != indent: break
            t = cur['text']; ci = _find_colon(t)
            if ci < 0: break
            key = self.flow_or_scalar(t[:ci].strip(), cur['line'])
            rest = t[ci+1:].strip(); line = cur['line']; self.i += 1
            if rest == '':
                nxt = self.peek()
                if nxt and nxt['indent'] > indent: val = self.parse_block(nxt['indent'])
                elif nxt and nxt['indent'] == indent and (nxt['text'] == '-' or nxt['text'].startswith('- ')): val = self.parse_seq(indent)
                else: val = None
            elif rest in ('|', '>', '|-', '>-', '|+', '>+'):
                val = self.block_scalar(rest, indent, line)
            else:
                if rest[0] in '[{': rest = self.collect_flow(rest, line)
                val = self.flow_or_scalar(rest, line)
            out[str(key)] = val
        return out
    def block_scalar(self, style, indent, line):
        collected = []
        while self.i < len(self.lines) and self.lines[self.i]['indent'] > indent:
            collected.append(self.lines[self.i]['text']); self.i += 1
        joiner = '\n' if style.startswith('|') else ' '
        v = joiner.join(collected)
        return v + ('\n' if collected and not style.endswith('-') and style.startswith('|') else '')
    def flow_or_scalar(self, s, line=1):
        s = s.strip()
        if s.startswith('&'):
            parts = s.split(None, 1); name = parts[0][1:]
            v = self.flow_or_scalar(parts[1], line) if len(parts) > 1 else None
            self.anchors[name] = v; return v
        if s.startswith('*'): return self.anchors.get(s[1:].strip())
        if s.startswith('!'):
            parts = s.split(None, 1); return self.flow_or_scalar(parts[1], line) if len(parts) > 1 else None
        if s.startswith('['):
            if not s.endswith(']'): raise YamlError('unterminated flow sequence', line, len(s)+1)
            inner = s[1:-1].strip()
            return [] if not inner else [self.flow_or_scalar(p, line) for p in _split_top(inner, line) if p.strip()]
        if s.startswith('{'):
            if not s.endswith('}'): raise YamlError('unterminated flow mapping', line, len(s)+1)
            inner = s[1:-1].strip(); out = {}
            if inner:
                for p in _split_top(inner, line):
                    if not p.strip(): continue
                    ci = _find_colon(p)
                    if ci < 0: raise YamlError('flow mapping entry missing :', line, 1)
                    out[str(self.flow_or_scalar(p[:ci].strip(), line))] = self.flow_or_scalar(p[ci+1:].strip(), line)
            return out
        if s.startswith('"'):
            try: return json.loads(s)
            except Exception: raise YamlError('invalid double-quoted string', line, 1)
        if s.startswith("'"):
            if len(s) < 2 or not s.endswith("'"): raise YamlError('unterminated single-quoted string', line, 1)
            return s[1:-1].replace("''", "'")
        low = s.lower()
        if low in ('null', '~', 'none', ''): return None
        if low in ('true', 'yes'): return True
        if low in ('false', 'no'): return False
        try: return int(s)
        except ValueError: pass
        try: return float(s)
        except ValueError: pass
        return s

def parse_yaml(text): return Parser(text).parse()
def lint_text(text):
    try: parse_yaml(text); return []
    except YamlError as e: return [str(e)]

USAGE = 'usage: mt_yaml_lint.py [--format text|json] FILE... (FILE is - for stdin)'
def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    fmt = 'text'; inputs = []; i = 0
    while i < len(argv):
        a = argv[i]
        if a == '--format':
            i += 1
            if i >= len(argv) or argv[i] not in ('text', 'json'):
                print(USAGE, file=sys.stderr); return 2
            fmt = argv[i]
        elif a.startswith('--format='):
            fmt = a.split('=', 1)[1]
            if fmt not in ('text', 'json'):
                print(USAGE, file=sys.stderr); return 2
        elif a in ('-h', '--help'):
            print(USAGE); return 0
        elif a.startswith('--'):
            print(USAGE, file=sys.stderr); return 2
        else:
            inputs.append(a)
        i += 1
    if not inputs:
        print(USAGE, file=sys.stderr); return 2
    results = []; io_error = False
    for path in inputs:
        try: text = sys.stdin.read() if path == '-' else open(path, encoding='utf-8').read()
        except OSError as e:
            io_error = True
            results.append({'file': path, 'ok': False, 'errors': [f'error: {e}']}); continue
        errs = lint_text(text)
        results.append({'file': path, 'ok': not errs, 'errors': errs})
    if fmt == 'json':
        print(json.dumps(results, indent=2))
    elif len(results) == 1 and not io_error:
        r = results[0]
        if r['ok']: print('ok')
        else:
            for e in r['errors']: print(e)
    else:
        for r in results:
            if r['ok']: print(f"{r['file']}: ok")
            else:
                for e in r['errors']: print(f"{r['file']}: {e}")
    if io_error: return 2
    return 0 if all(r['ok'] for r in results) else 1
if __name__ == '__main__': sys.exit(main())
