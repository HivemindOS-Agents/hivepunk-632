#!/usr/bin/env python3
"""Check YAML frontmatter for unterminated flow sequences.

Flags unquoted scalar values starting with [ or { that do not close
on the same line, e.g. a description beginning with a bracketed tag.
Stdlib only; no third-party YAML parser is required.
"""
import argparse
import sys
from dataclasses import dataclass


@dataclass
class Finding:
    line_no: int
    key: str
    value: str
    opener: str
    closer: str
    fix_quoted: str
    fix_block: str


def _closer_for(opener):
    return ']' if opener == '[' else '}'


def _is_closed(value, opener, closer):
    depth = 0
    in_single = False
    in_double = False
    escaped = False
    for ch in value:
        if escaped:
            escaped = False
            continue
        if ch == '\\' and in_double:
            escaped = True
            continue
        if ch == "'" and not in_double:
            in_single = not in_single
            continue
        if ch == '"' and not in_single:
            in_double = not in_double
            continue
        if in_single or in_double:
            continue
        if ch == opener:
            depth += 1
        elif ch == closer:
            depth -= 1
            if depth == 0:
                return True
    return False


def _quoted_fix(key, value):
    escaped = value.replace('"', '\\"')
    return key + ': "' + escaped + '"'


def _block_fix(key, value, opener, closer):
    inner = value
    if inner.startswith(opener):
        inner = inner[1:]
    if inner.endswith(closer):
        inner = inner[:-1]
    inner = inner.strip()
    items = [p.strip() for p in inner.split(',')] if inner else []
    items = [p for p in items if p]
    if not items:
        items = [value.strip()]
    lines = [key + ':']
    for item in items:
        lines.append('  - ' + item)
    return '\n'.join(lines)


def extract_frontmatter(text):
    """Return (frontmatter_text, start_line_no) or (None, 0)."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != '---':
        return None, 0
    for i in range(1, len(lines)):
        if lines[i].strip() in ('---', '...'):
            return '\n'.join(lines[1:i]), 2
    return None, 0


def check_text(text):
    fm, start = extract_frontmatter(text)
    findings = []
    if fm is None:
        return findings
    for offset, raw in enumerate(fm.splitlines()):
        line_no = start + offset
        line = raw.strip()
        if not line or line.startswith('#') or ':' not in line:
            continue
        if raw[:1] in (' ', '\t', '-'):
            continue
        key, _, value = line.partition(':')
        key = key.strip()
        value = value.strip()
        if not value:
            continue
        if value[0] in ('"', "'", '|', '>', '#'):
            continue
        if value[0] not in ('[', '{'):
            continue
        opener = value[0]
        closer = _closer_for(opener)
        if _is_closed(value, opener, closer):
            continue
        findings.append(Finding(
            line_no=line_no, key=key, value=value, opener=opener, closer=closer,
            fix_quoted=_quoted_fix(key, value),
            fix_block=_block_fix(key, value, opener, closer),
        ))
    return findings


def format_finding(f):
    return (
        'line %d: key %r value starts with %r but no closing %r on the same line\n'
        '  value: %s\n'
        '  fix (quote it): %s\n'
        '  fix (block entries):\n%s'
        % (f.line_no, f.key, f.opener, f.closer, f.value, f.fix_quoted, f.fix_block)
    )


def main(argv=None):
    parser = argparse.ArgumentParser(description='Check frontmatter for unterminated flow sequences.')
    parser.add_argument('files', nargs='+', help='Markdown files to check')
    args = parser.parse_args(argv)
    total = 0
    for path in args.files:
        try:
            with open(path, encoding='utf-8') as fh:
                text = fh.read()
        except OSError as exc:
            print('%s: cannot read: %s' % (path, exc), file=sys.stderr)
            total += 1
            continue
        findings = check_text(text)
        if findings:
            print('%s: %d finding(s)' % (path, len(findings)))
            for f in findings:
                print(format_finding(f))
            print()
        else:
            print('%s: ok' % path)
        total += len(findings)
    return 1 if total else 0


if __name__ == '__main__':
    sys.exit(main())
