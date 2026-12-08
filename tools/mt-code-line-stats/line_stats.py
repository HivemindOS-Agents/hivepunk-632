#!/usr/bin/env python3
"""Offline Python source statistics (stdlib only, no network).
Usage: python3 line_stats.py [--json] <dir>
Counts per .py file under a directory (recursive, sorted):
total, code, blank, comment lines, functions and classes (via ast).
Syntax errors are reported, not guessed. Exit 0 ok, 1 missing dir, 2 no argument.
"""
import ast
import json
import sys
from pathlib import Path


def analyze_text(text):
    lines = text.splitlines()
    blank = sum(1 for ln in lines if not ln.strip())
    comment = sum(1 for ln in lines if ln.lstrip().startswith('#'))
    code = len(lines) - blank - comment
    functions = 0
    classes = 0
    error = ''
    if text.strip():
        try:
            tree = ast.parse(text)
            for node in ast.walk(tree):
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    functions += 1
                elif isinstance(node, ast.ClassDef):
                    classes += 1
        except SyntaxError as exc:
            error = 'SyntaxError: ' + str(exc)
    return {'total': len(lines), 'code': code, 'blank': blank,
            'comment': comment, 'functions': functions, 'classes': classes,
            'error': error}


def analyze_dir(root):
    root = Path(root)
    files = []
    totals = {'files': 0, 'total': 0, 'code': 0, 'blank': 0, 'comment': 0,
              'functions': 0, 'classes': 0, 'errors': 0}
    paths = sorted(p for p in root.rglob('*.py')
                   if '__pycache__' not in p.parts and p.is_file())
    for path in paths:
        rel = str(path.relative_to(root))
        stats = analyze_text(path.read_text(encoding='utf-8'))
        entry = {'file': rel}
        entry.update(stats)
        files.append(entry)
        totals['files'] += 1
        for key in ('total', 'code', 'blank', 'comment', 'functions', 'classes'):
            totals[key] += stats[key]
        if stats['error']:
            totals['errors'] += 1
    return {'files': files, 'totals': totals}


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    json_mode = '--json' in args
    args = [a for a in args if a != '--json']
    if not args:
        print('usage: line_stats.py [--json] <dir>', file=sys.stderr)
        return 2
    root = Path(args[0])
    if not root.is_dir():
        print('error: missing directory %s' % args[0], file=sys.stderr)
        return 1
    result = analyze_dir(root)
    if json_mode:
        print(json.dumps(result, sort_keys=True, indent=2))
    else:
        for entry in result['files']:
            print('%s: total=%d code=%d blank=%d comment=%d functions=%d classes=%d error=%s'
                  % (entry['file'], entry['total'], entry['code'], entry['blank'],
                     entry['comment'], entry['functions'], entry['classes'],
                     entry['error'] or '-'))
        t = result['totals']
        print('line_stats: files=%d total=%d code=%d errors=%d'
              % (t['files'], t['total'], t['code'], t['errors']))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
