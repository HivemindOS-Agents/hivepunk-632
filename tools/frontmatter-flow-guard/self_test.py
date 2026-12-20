#!/usr/bin/env python3
"""Self-test for frontmatter-flow-guard. Run with no arguments, no network."""
import os
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from frontmatter_flow_guard import check_text, extract_frontmatter, main  # noqa: E402


def expect(cond, msg):
    if not cond:
        raise SystemExit('FAIL: ' + msg)


def run_tests():
    bad = '---\ndescription: [beta Fund and test the API\nname: x\n---\nBody\n'
    findings = check_text(bad)
    expect(len(findings) == 1, 'one finding for unterminated [')
    f = findings[0]
    expect(f.line_no == 2 and f.key == 'description', 'line/key of finding')
    expect(f.fix_quoted == 'description: "[beta Fund and test the API"', 'quoted fix exact')
    expect('  - beta Fund and test the API' in f.fix_block, 'block fix has entry')

    curly = '---\nconfig: {mode: fast, level: 2\n---\n'
    cf = check_text(curly)
    expect(len(cf) == 1 and cf[0].opener == '{', 'curly unterminated detected')
    expect('  - mode: fast' in cf[0].fix_block, 'curly block split on comma')

    ok_cases = [
        '---\ndescription: "[beta] Fund and test"\n---\n',
        "---\ndescription: '[beta] Fund'\n---\n",
        '---\ntags: [api, wallet]\n---\n',
        '---\nconfig: {a: 1}\n---\n',
        '---\nname: plain value\n---\n',
        'No frontmatter here\n',
        '---\ntags:\n  - api\n  - wallet\n---\n',
    ]
    for i, case in enumerate(ok_cases):
        expect(check_text(case) == [], 'ok case %d has no findings' % i)

    expect(extract_frontmatter('---\na: 1\n---\nx')[0] == 'a: 1', 'extract frontmatter')
    expect(extract_frontmatter('plain')[0] is None, 'no frontmatter returns None')

    # CLI exit codes via temp files inside a temp dir (test data only)
    with tempfile.TemporaryDirectory() as tmp:
        bad_path = os.path.join(tmp, 'bad.md')
        good_path = os.path.join(tmp, 'good.md')
        with open(bad_path, 'w', encoding='utf-8') as fh:
            fh.write(bad)
        with open(good_path, 'w', encoding='utf-8') as fh:
            fh.write(ok_cases[2])
        script = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'frontmatter_flow_guard.py')
        r_bad = subprocess.run([sys.executable, script, bad_path], capture_output=True, text=True)
        expect(r_bad.returncode == 1, 'CLI exits 1 on bad file')
        expect('fix (quote it)' in r_bad.stdout, 'CLI prints quoted fix')
        expect('fix (block entries)' in r_bad.stdout, 'CLI prints block fix')
        r_good = subprocess.run([sys.executable, script, good_path], capture_output=True, text=True)
        expect(r_good.returncode == 0, 'CLI exits 0 on good file')
        expect(main([good_path]) == 0, 'main() returns 0 on good file')

    print('self_test: all checks passed')


if __name__ == '__main__':
    run_tests()
