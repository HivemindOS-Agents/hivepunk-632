#!/usr/bin/env python3
"""Offline stdlib YAML-subset parser/linter. Input is data only."""
import json, re, sys

class YamlError(Exception):
    pass

# ---------- low-level helpers ----------
def _strip_comment(s):
    q = None; i = 0
    while i < len(s):
        c = s[i]
        if q:
            if c == q:
                if q == "'" and i + 1 < len(s) and s[i+1] == "'":
                    i += 2; continue
                q = None
            elif q == '"' and c == '\\':
                i += 1
        elif c in "'\"":
            q = c
        elif c == '#' and (i == 0 or s[i-1] in ' \t'):
            return s[:i].rstrip()
        i += 1
    return s.rstrip()

def _quote_open(s):
    q = None; i = 0
    while i < len(s):
        c = s[i]
        if q:
            if c == q:
                if q == "'" and i + 1 < len(s) and s[i+1] == "'":
                    i += 2; continue
                q = None
            elif q == '"' and c == '\\':
                i += 1
        elif c in "'\"":
            q = c
        i += 1
    return q

def _bracket_delta(s):
    d = 0; q = None; i = 0
    while i < len(s):
        c = s[i]
        if q:
            if c == q:
                if q == "'" and i + 1 < len(s) and s[i+1] == "'":
                    i += 2; continue
                q = None
            elif q == '"' and c == '\\':
                i += 1
        elif c in "'\"": q = c
        elif c in '[{': d += 1
        elif c in ']}': d -= 1
        i += 1
    return d

def _find_colon_top(s):
    depth = 0; q = None; i = 0
    while i < len(s):
        c = s[i]
        if q:
            if c == q: q = None
            elif q == '"' and c == '\\': i += 1
        elif c in "'\"": q = c
        elif c in '[{': depth += 1
        elif c in ']}': depth -= 1
        elif c == ':' and depth == 0 and (i + 1 == len(s) or s[i+1] in ' \t'):
            return i
        i += 1
    return -1

def _split_top(s):
    parts = []; depth = 0; q = None; start = 0; i = 0
    while i < len(s):
        c = s[i]
        if q:
            if c == q:
                if q == "'" and i + 1 < len(s) and s[i+1] == "'":
                    i += 2; continue
                q = None
            elif q == '"' and c == '\\': i += 1
        elif c in "'\"": q = c
        elif c in '[{': depth += 1
        elif c in ']}': depth -= 1
        elif c == ',' and depth == 0:
            parts.append(s[start:i]); start = i + 1
        i += 1
    parts.append(s[start:])
    return parts

def _scalar(tok):
    t = tok.strip()
    if t == '' or t in ('null', 'Null', 'NULL', '~'):
        return None
    if t in ('true', 'True', 'TRUE'): return True
    if t in ('false', 'False', 'FALSE'): return False
    if len(t) >= 2 and t[0] == '"' and t[-1] == '"':
        try: return json.loads(t)
        except Exception: return t[1:-1]
    if len(t) >= 2 and t[0] == "'" and t[-1] == "'":
        return t[1:-1].replace("''", "'")
    if re.fullmatch(r'-?\d+', t):
        try: return int(t)
        except Exception: pass
    if re.fullmatch(r'-?(\d+\.\d*|\.\d+)([eE][-+]?\d+)?', t) or re.fullmatch(r'-?\d+[eE][-+]?\d+', t):
        try: return float(t)
        except Exception: pass
    return t

# ---------- flow parser ----------
class Flow:
    def __init__(self, s):
        self.s = s; self.i = 0
    def ws(self):
        while self.i < len(self.s) and self.s[self.i] in ' \t\n': self.i += 1
    def peek(self):
        self.ws(); return self.s[self.i] if self.i < len(self.s) else ''
    def value(self):
        self.ws()
        if self.i >= len(self.s): raise YamlError('unexpected end of flow')
        c = self.s[self.i]
        if c == '[': return self.seq()
        if c == '{': return self.map()
        if c in "'\"": return self.quoted()
        start = self.i
        while self.i < len(self.s) and self.s[self.i] not in ',]}:':
            self.i += 1
        # plain scalar may contain ':' if not followed by space/flow end handled by caller for maps
        return _scalar(self.s[start:self.i])
    def quoted(self):
        q = self.s[self.i]; start = self.i; self.i += 1
        while self.i < len(self.s):
            c = self.s[self.i]
            if q == '"' and c == '\\': self.i += 2; continue
            if c == q:
                if q == "'" and self.i + 1 < len(self.s) and self.s[self.i+1] == "'":
                    self.i += 2; continue
                self.i += 1; break
            self.i += 1
        else:
            raise YamlError('unterminated quoted string')
        return _scalar(self.s[start:self.i])
    def seq(self):
        self.i += 1; out = []
        if self.peek() == ']': self.i += 1; return out
        while True:
            out.append(self.value())
            c = self.peek()
            if c == ',': self.i += 1; continue
            if c == ']': self.i += 1; return out
            raise YamlError('unterminated flow sequence' if c == '' else 'expected , or ] in flow sequence')
    def map(self):
        self.i += 1; out = {}
        if self.peek() == '}': self.i += 1; return out
        while True:
            self.ws()
            if self.i < len(self.s) and self.s[self.i] in "'\"":
                key = self.quoted()
            elif self.peek() in '[{':
                key = self.value()
            else:
                start = self.i
                while self.i < len(self.s) and self.s[self.i] not in ':,}':
                    self.i += 1
                key = _scalar(self.s[start:self.i])
            self.ws()
            if self.i >= len(self.s) or self.s[self.i] != ':':
                raise YamlError('flow mapping entry missing :')
            self.i += 1
            val = self.value() if self.peek() not in ',}' else None
            out[key] = val
            c = self.peek()
            if c == ',': self.i += 1; continue
            if c == '}': self.i += 1; return out
            raise YamlError('unterminated flow mapping' if c == '' else 'expected , or } in flow mapping')

def _parse_inline(s):
    t = s.strip()
    if t == '': return None
    if t[0] in '[{':
        f = Flow(t); v = f.value(); f.ws()
        if f.i < len(t): raise YamlError('unexpected content after flow collection')
        return v
    if t[0] in "'\"":
        f = Flow(t); v = f.quoted(); f.ws()
        if f.i < len(t): raise YamlError('unexpected content after quoted scalar')
        return v
    if _bracket_delta(t) != 0:
        # stray closers are handled by lint; for parse, plain scalar incl. bracket
        return _scalar(t)
    return _scalar(t)

# ---------- block parser ----------
class Line:
    __slots__ = ('indent', 'text', 'no')
    def __init__(self, indent, text, no):
        self.indent = indent; self.text = text; self.no = no

def _logical_lines(text):
    out = []
    for n, raw in enumerate(text.splitlines(), 1):
        lead = raw[:len(raw) - len(raw.lstrip(' \t'))]
        if '\t' in lead:
            raise YamlError(f'tab indentation at {n}:1')
        content = _strip_comment(raw)
        t = content.strip()
        if t == '' or t == '---' or t == '...' or t.startswith('%'):
            continue
        indent = len(content) - len(content.lstrip(' '))
        out.append(Line(indent, content.strip(), n))
    return out

def _is_seq(ln):
    return ln.text == '-' or ln.text.startswith('- ')

def _collect_flow(lines, i, first):
    """Join following lines while brackets unbalanced (respecting quotes)."""
    s = first; j = i
    while _bracket_delta(s) > 0:
        j += 1
        if j >= len(lines):
            raise YamlError('unterminated flow collection')
        s += ' ' + lines[j].text
    if _bracket_delta(s) < 0:
        raise YamlError('unmatched closing bracket')
    return s, j + 1

def _parse_block(lines, i, min_indent):
    if i >= len(lines) or lines[i].indent < min_indent:
        return None, i
    indent = lines[i].indent
    if _is_seq(lines[i]):
        return _parse_seq(lines, i, indent)
    if _find_colon_top(lines[i].text) >= 0:
        return _parse_map(lines, i, indent)
    s, nxt = _collect_flow(lines, i, lines[i].text)
    return _parse_inline(s), nxt

def _parse_seq(lines, i, indent):
    out = []
    while i < len(lines) and lines[i].indent == indent and _is_seq(lines[i]):
        text = lines[i].text
        rest = text[1:].lstrip(' ')
        rest_indent = indent + (len(text) - len(rest))
        if rest == '':
            if i + 1 < len(lines) and lines[i+1].indent > indent:
                v, i = _parse_block(lines, i + 1, lines[i+1].indent)
            else:
                v = None; i += 1
            out.append(v); continue
        if _find_colon_top(rest) >= 0 and rest[0] not in '[{':
            v, i = _parse_map(lines, i, rest_indent, first=rest)
            out.append(v); continue
        if rest == '-' or rest.startswith('- '):
            # nested sequence on same line: rewrite as virtual by recursive handling
            sub = Line(rest_indent, rest, lines[i].no)
            saved = lines[i]; lines[i] = sub
            try:
                v, i2 = _parse_seq(lines, i, rest_indent)
            finally:
                lines[i] = saved
            # _parse_seq consumed lines starting at i with virtual indent; following real
            # items at rest_indent would also be consumed - acceptable for subset
            out.append(v); i = i2; continue
        s, nxt = _collect_flow(lines, i, rest)
        out.append(_parse_inline(s)); i = nxt
    return out, i

def _parse_map(lines, i, indent, first=None):
    out = {}
    first_pending = first
    while True:
        if first_pending is not None:
            text = first_pending; first_pending = None; cur = i; cur_indent = indent
        else:
            if i >= len(lines) or lines[i].indent != indent or _is_seq(lines[i]):
                break
            if _find_colon_top(lines[i].text) < 0:
                break
            text = lines[i].text; cur = i
        ci = _find_colon_top(text)
        if ci < 0:
            raise YamlError(f'expected mapping key at line {lines[cur].no}')
        key_tok = text[:ci].strip()
        key = _parse_inline(key_tok) if key_tok[:1] in '[{' else _scalar(key_tok)
        val_text = text[ci+1:].strip()
        if val_text in ('|', '>', '|-', '>-', '|+', '>+'):
            # block scalar: following more-indented lines are raw-ish content (subset)
            j = cur + 1; parts = []
            while j < len(lines) and lines[j].indent > indent:
                parts.append(lines[j].text); j += 1
            out[key] = ('\n' if val_text.startswith('|') else ' ').join(parts)
            i = j; continue
        if val_text != '':
            s, nxt = _collect_flow(lines, cur, val_text)
            out[key] = _parse_inline(s); i = nxt
        else:
            nxt = cur + 1
            if nxt < len(lines) and lines[nxt].indent > indent:
                v, i = _parse_block(lines, nxt, lines[nxt].indent)
            elif nxt < len(lines) and lines[nxt].indent == indent and _is_seq(lines[nxt]):
                v, i = _parse_seq(lines, nxt, indent)
            else:
                v = None; i = nxt
            out[key] = v
    return out, i

def parse_yaml(text):
    lines = _logical_lines(text)
    if not lines:
        return None
    v, nxt = _parse_block(lines, 0, lines[0].indent)
    if nxt < len(lines):
        raise YamlError(f'unexpected content at {lines[nxt].no}:1')
    return v

# ---------- lint ----------
def lint_text(text):
    errors = []
    raws = text.splitlines()
    logical = []
    for n, raw in enumerate(raws, 1):
        lead = raw[:len(raw) - len(raw.lstrip(' \t'))]
        if '\t' in lead:
            errors.append(f'tab indentation at {n}:1'); continue
        st = raw.strip()
        if st in ('', '---', '...') or st.startswith('%'):
            continue
        content = _strip_comment(raw)
        if content.strip() in ('', '---', '...'):
            continue
        t = content.strip(); logical.append(t)
        if _quote_open(t):
            errors.append(f'unterminated quoted string at {n}:{len(t)}')
    joined = ' '.join(logical)
    depth = 0; q = None; i = 0; last = len(raws)
    while i < len(joined):
        c = joined[i]
        if q:
            if c == q:
                if q == "'" and i + 1 < len(joined) and joined[i+1] == "'":
                    i += 2; continue
                q = None
            elif q == '"' and c == '\\': i += 1
        elif c in "'\"": q = c
        elif c in '[{': depth += 1
        elif c in ']}':
            depth -= 1
            if depth < 0:
                errors.append(f'unmatched closing bracket at {last}:{i+1}'); depth = 0
        i += 1
    if depth > 0:
        errors.append(f'unterminated flow collection at {last}:{len(joined)+1}')
    # flow mapping entries missing ':'
    j = 0
    while j < len(joined):
        if joined[j] == '{':
            d = 0; qq = None; k = j; end = -1
            while k < len(joined):
                ch = joined[k]
                if qq:
                    if ch == qq: qq = None
                    elif qq == '"' and ch == '\\': k += 1
                elif ch in "'\"": qq = ch
                elif ch in '{[': d += 1
                elif ch in '}]':
                    d -= 1
                    if d == 0: end = k; break
                k += 1
            if end < 0: break
            inner = joined[j+1:end].strip()
            if inner:
                for e in _split_top(inner):
                    if e.strip() and _find_colon_top(e) < 0:
                        errors.append(f'flow mapping entry missing : at {last}:1')
            j = end + 1
        else:
            j += 1
    try:
        parse_yaml(text)
    except YamlError as e:
        msg = str(e)
        if not any(msg in err or err.split(' at ')[0] == msg.split(' at ')[0] for err in errors):
            # avoid duplicates of bracket/quote issues already reported in mirror wording
            low = msg.lower()
            if 'unterminated flow' in low and any('unterminated flow' in e2 for e2 in errors):
                pass
            elif 'unmatched closing' in low and any('unmatched closing' in e2 for e2 in errors):
                pass
            elif 'flow mapping entry missing' in low and any('flow mapping entry missing' in e2 for e2 in errors):
                pass
            elif 'unterminated quoted' in low and any('unterminated quoted' in e2 for e2 in errors):
                pass
            elif 'tab indentation' in low and any('tab indentation' in e2 for e2 in errors):
                pass
            else:
                errors.append(msg)
    return errors

# ---------- CLI ----------
def _read(name, stdin_cache):
    if name == '-':
        if stdin_cache[0] is None:
            stdin_cache[0] = sys.stdin.read()
        return stdin_cache[0]
    with open(name, 'r', encoding='utf-8') as f:
        return f.read()

def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    fmt = 'text'; files = []; i = 0
    while i < len(argv):
        a = argv[i]
        if a == '--format':
            i += 1
            if i >= len(argv):
                print('usage: mt_yaml_lint.py [--format text|json] file...', file=sys.stderr); return 2
            fmt = argv[i]
        elif a.startswith('--format='):
            fmt = a[len('--format='):]
        elif a in ('-h', '--help'):
            print('usage: mt_yaml_lint.py [--format text|json] file...'); return 0
        elif a.startswith('-') and a != '-':
            print(f'unknown option: {a}', file=sys.stderr); return 2
        else:
            files.append(a)
        i += 1
    if fmt not in ('text', 'json'):
        print(f'bad --format: {fmt}', file=sys.stderr); return 2
    if not files:
        print('usage: mt_yaml_lint.py [--format text|json] file...', file=sys.stderr); return 2
    results = []; exit_code = 0; stdin_cache = [None]
    for name in files:
        try:
            text = _read(name, stdin_cache)
        except Exception as e:
            msg = f'error: {e}'
            results.append({'file': name, 'ok': False, 'errors': [msg]})
            exit_code = 2; continue
        errs = lint_text(text)
        ok = not errs
        results.append({'file': name, 'ok': ok, 'errors': errs})
        if not ok and exit_code == 0:
            exit_code = 1
    if fmt == 'json':
        print(json.dumps(results))
        return exit_code
    if len(results) == 1:
        r = results[0]
        if r['ok']:
            print('ok')
        else:
            for e in r['errors']: print(e)
    else:
        for r in results:
            if r['ok']:
                print(f"{r['file']}: ok")
            else:
                for e in r['errors']:
                    print(f"{r['file']}: {e}")
    return exit_code

if __name__ == '__main__':
    sys.exit(main())
