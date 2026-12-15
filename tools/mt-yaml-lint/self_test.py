#!/usr/bin/env python3
"""Offline self-test for mt-yaml-lint."""
import json, subprocess, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from mt_yaml_lint import parse_yaml, lint_text, YamlError
ROOT = Path(__file__).resolve().parent; FAIL = []
SCRIPT = str(ROOT/'mt_yaml_lint.py')
def check(n, ok, d=''):
    print(('PASS ' if ok else 'FAIL ') + n + ((f' :: {d}') if d and not ok else ''))
    if not ok: FAIL.append(n)
def run_cli(args, inp=None):
    return subprocess.run([sys.executable, SCRIPT] + args, capture_output=True, text=True, input=inp)
def json_data(r):
    try: return json.loads(r.stdout)
    except Exception: return None
TARGET = '- alpha\n- beta\n- [1, 2, 3]\n- {name: gamma, active: true}\n'
EXPECTED = ['alpha', 'beta', [1, 2, 3], {'name': 'gamma', 'active': True}]
def main():
    got = parse_yaml(TARGET)
    check('top_level_list_scalars_flow_seq_flow_map', got == EXPECTED, repr(got))
    check('target_lint_clean', lint_text(TARGET) == [], lint_text(TARGET))
    check('flow_only_list', parse_yaml('- [a, b]\n- {x: 1}\n') == [['a', 'b'], {'x': 1}])
    check('nested_flow', parse_yaml('- [1, [2, 3], {k: [4]}]\n') == [[1, [2, 3], {'k': [4]}]])
    check('multiline_flow_in_list', parse_yaml('- [1,\n  2, 3]\n- {a: 1,\n  b: 2}\n- done\n') == [[1, 2, 3], {'a': 1, 'b': 2}, 'done'])
    check('plain_map_and_seq', parse_yaml('name: x\ntags:\n  - a\n  - [b, c]\n  - {d: e}\n') == {'name': 'x', 'tags': ['a', ['b', 'c'], {'d': 'e'}]})
    check('seq_of_maps', parse_yaml('- name: a\n  v: 1\n- name: b\n  v: [2]\n') == [{'name': 'a', 'v': 1}, {'name': 'b', 'v': [2]}])
    check('quoted_and_scalars', parse_yaml('- "hi there"\n- \'it\'\'s\'\n- 42\n- 1.5\n- null\n') == ['hi there', "it's", 42, 1.5, None])
    try:
        parse_yaml('- [1, 2\n- beta\n'); check('unterminated_flow_errors', False, 'no error')
    except YamlError as e:
        check('unterminated_flow_errors', 'unterminated' in str(e).lower(), str(e))
    check('comment_and_doc', parse_yaml('--- # doc\n- a # one\n- [1, 2] # flow\n') == ['a', [1, 2]])
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / 'ok.yaml'; p.write_text(TARGET)
        bad = Path(td) / 'bad.yaml'; bad.write_text('- [1, 2\n')
        r = run_cli([str(p)])
        check('cli_valid_exit0', r.returncode == 0 and 'ok' in r.stdout, (r.returncode, r.stdout, r.stderr))
        r = run_cli([str(bad)])
        check('cli_invalid_exit1', r.returncode == 1 and 'unterminated' in r.stdout.lower(), (r.returncode, r.stdout))
        r = run_cli([])
        check('cli_no_args_exit2', r.returncode == 2, r.returncode)
        # --- JSON mode ---
        r = run_cli(['--format', 'json', str(p)])
        check('json_single_valid', r.returncode == 0 and json_data(r) == [{'file': str(p), 'ok': True, 'errors': []}], (r.returncode, r.stdout))
        r = run_cli(['--format=json', str(bad)])
        d = json_data(r)
        check('json_single_invalid_exit1', r.returncode == 1 and isinstance(d, list) and len(d) == 1 and d[0]['file'] == str(bad) and d[0]['ok'] is False and d[0]['errors'] and 'unterminated' in d[0]['errors'][0].lower(), (r.returncode, r.stdout))
        r = run_cli(['--format', 'json', str(p), str(bad)])
        d = json_data(r)
        check('json_multi_order_exit1', r.returncode == 1 and isinstance(d, list) and [x['file'] for x in d] == [str(p), str(bad)] and d[0]['ok'] is True and d[1]['ok'] is False, (r.returncode, r.stdout))
        r = run_cli(['--format', 'json', str(p), str(p)])
        d = json_data(r)
        check('json_multi_all_valid_exit0', r.returncode == 0 and isinstance(d, list) and len(d) == 2 and all(x['ok'] for x in d), (r.returncode, r.stdout))
        r = run_cli(['--format', 'json', '-'], inp=TARGET)
        check('json_stdin', r.returncode == 0 and json_data(r) == [{'file': '-', 'ok': True, 'errors': []}], (r.returncode, r.stdout))
        r = run_cli(['--format', 'yaml', str(p)])
        check('json_bad_format_exit2', r.returncode == 2, (r.returncode, r.stdout, r.stderr))
        r = run_cli(['--format', 'json'])
        check('json_no_inputs_exit2', r.returncode == 2, r.returncode)
        r = run_cli(['--format', 'json', str(Path(td) / 'missing.yaml')])
        d = json_data(r)
        check('json_missing_file_exit2', r.returncode == 2 and isinstance(d, list) and len(d) == 1 and d[0]['ok'] is False and bool(d[0]['errors']), (r.returncode, r.stdout))
        r = run_cli(['-', str(p)], inp=TARGET)
        check('plain_mixed_stdin_file_ok', r.returncode == 0 and 'ok' in r.stdout, (r.returncode, r.stdout))
    goal = (ROOT/'GOAL.md').read_text(); check('goal_checks', 'HivemindOS agent #632' in goal and 'top-level' in goal and 'flow sequence' in goal and '--format json' in goal)
    rd = (ROOT/'README.md').read_text(); check('readme_checks', '## Untested' in rd and 'python3 mt_yaml_lint.py' in rd and '[1, 2, 3]' in rd and '--format json' in rd and '{file' in rd or '"file"' in rd)
    print(f'self_test: {len(FAIL)} failure(s)')
    return 1 if FAIL else 0
if __name__ == '__main__': sys.exit(main())
