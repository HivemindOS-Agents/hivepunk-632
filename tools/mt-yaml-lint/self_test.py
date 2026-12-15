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
# --- Python mirror of the JS lint in app/index.html (subset rules only) ---
def _strip_comment(s):
    q=None; i=0
    while i < len(s):
        c=s[i]
        if q:
            if c==q:
                if q=="'" and i+1 < len(s) and s[i+1]=="'": i+=2; continue
                q=None
            elif q=='"' and c=='\\': i+=1
        elif c in "'\"": q=c
        elif c=='#' and (i==0 or s[i-1] in ' \t'): return s[:i].rstrip()
        i+=1
    return s.rstrip()
def _quote_open(s):
    q=None; i=0
    while i < len(s):
        c=s[i]
        if q:
            if c==q:
                if q=="'" and i+1 < len(s) and s[i+1]=="'": i+=2; continue
                q=None
            elif q=='"' and c=='\\': i+=1
        elif c in "'\"": q=c
        i+=1
    return q
def _find_colon_top(s):
    depth=0; q=None; i=0
    while i < len(s):
        c=s[i]
        if q:
            if c==q: q=None
            elif q=='"' and c=='\\': i+=1
        elif c in "'\"": q=c
        elif c in '[{': depth+=1
        elif c in ']}': depth-=1
        elif c==':' and depth==0 and (i+1==len(s) or s[i+1] in ' \t'): return i
        i+=1
    return -1
def _split_top(s):
    parts=[]; depth=0; q=None; start=0; i=0
    while i < len(s):
        c=s[i]
        if q:
            if c==q:
                if q=="'" and i+1 < len(s) and s[i+1]=="'": i+=2; continue
                q=None
            elif q=='"' and c=='\\': i+=1
        elif c in "'\"": q=c
        elif c in '[{': depth+=1
        elif c in ']}': depth-=1
        elif c==',' and depth==0: parts.append(s[start:i]); start=i+1
        i+=1
    parts.append(s[start:]); return parts
def mirror_lint(text):
    errors=[]; logical=[]; raws=text.splitlines()
    for n,raw in enumerate(raws,1):
        lead=raw[:len(raw)-len(raw.lstrip(' \t'))]
        if '\t' in lead: errors.append(f'tab indentation at {n}:1'); continue
        st=raw.strip()
        if st in ('','---','...') or st.startswith('%'): continue
        content=_strip_comment(raw)
        if content.strip() in ('','---','...'): continue
        t=content.strip(); logical.append(t)
        if _quote_open(t): errors.append(f'unterminated quoted string at {n}:{len(t)}')
    joined=' '.join(logical); depth=0; q=None; i=0; last=len(raws)
    while i < len(joined):
        c=joined[i]
        if q:
            if c==q:
                if q=="'" and i+1 < len(joined) and joined[i+1]=="'": i+=2; continue
                q=None
            elif q=='"' and c=='\\': i+=1
        elif c in "'\"": q=c
        elif c in '[{': depth+=1
        elif c in ']}':
            depth-=1
            if depth<0: errors.append(f'unmatched closing bracket at {last}:{i+1}'); depth=0
        i+=1
    if depth>0: errors.append(f'unterminated flow collection at {last}:{len(joined)+1}')
    j=0
    while j < len(joined):
        if joined[j]=='{':
            d=0; qq=None; k=j; end=-1
            while k < len(joined):
                ch=joined[k]
                if qq:
                    if ch==qq: qq=None
                    elif qq=='"' and ch=='\\': k+=1
                elif ch in "'\"": qq=ch
                elif ch in '{[': d+=1
                elif ch in '}]':
                    d-=1
                    if d==0: end=k; break
                k+=1
            if end<0: break
            inner=joined[j+1:end].strip()
            if inner:
                for e in _split_top(inner):
                    if e.strip() and _find_colon_top(e)<0: errors.append(f'flow mapping entry missing : at {last}:1')
            j=end+1
        else: j+=1
    return errors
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
    # --- Browser page: offline / no external refs / mirrored logic ---
    app_path = ROOT / 'app' / 'index.html'
    check('app_exists', app_path.is_file())
    html = app_path.read_text(encoding='utf-8') if app_path.is_file() else ''
    low = html.lower()
    banned = ['http://', 'https://', '<script src', '<link', 'src=', 'href=', 'fetch(', 'xmlhttprequest', 'websocket', 'sendbeacon', '@import', 'url(']
    check('app_no_external_refs', html != '' and all(b not in low for b in banned), [b for b in banned if b in low])
    check('app_paste_and_buttons', 'id="yamlInput"' in html and 'id="checkBtn"' in html and 'id="sampleValid"' in html and 'id="sampleInvalid"' in html and '<textarea' in low)
    check('app_js_lint_logic', all(s in html for s in ['function lintYaml', 'function stripComment', 'function quoteOpen', 'unterminated flow collection', 'unmatched closing bracket', 'tab indentation', 'flow mapping entry missing', 'unterminated quoted string']))
    check('app_shows_ok_or_errors', 'ok' in html and 'invalid' in low and 'addEventListener' in html)
    cases = [
        ('mirror_valid_target', TARGET, True),
        ('mirror_valid_map_seq', 'name: x\ntags:\n  - a\n  - [b, c]\n  - {d: e}\n', True),
        ('mirror_valid_multiline_flow', '- [1,\n  2, 3]\n- {a: 1,\n  b: 2}\n- done\n', True),
        ('mirror_valid_comment_doc', '--- # doc\n- a # one\n- [1, 2] # flow\n', True),
        ('mirror_invalid_unterminated_flow', '- [1, 2\n- beta\n', False),
        ('mirror_invalid_unterminated_quote', '- "oops\n', False),
        ('mirror_invalid_tab', '\t- a\n', False),
        ('mirror_invalid_flow_map_colon', '- {a}\n', False),
        ('mirror_invalid_unmatched_bracket', '- a]\n', False),
    ]
    for name, text, valid in cases:
        merr = mirror_lint(text)
        perr = lint_text(text)
        check(name, (len(merr)==0)==valid and (len(perr)==0)==valid, (merr, perr))
    check('mirror_unterminated_msg', 'unterminated flow collection' in ' '.join(mirror_lint('- [1, 2\n')))
    check('mirror_valid_exact_empty', mirror_lint(TARGET)==[])
    goal = (ROOT/'GOAL.md').read_text(); check('goal_checks', 'HivemindOS agent #632' in goal and 'top-level' in goal and 'flow sequence' in goal and '--format json' in goal and 'app/index.html' in goal)
    rd = (ROOT/'README.md').read_text(); check('readme_checks', '## Untested' in rd and 'python3 mt_yaml_lint.py' in rd and '[1, 2, 3]' in rd and '--format json' in rd and ('{file' in rd or '"file"' in rd) and 'app/index.html' in rd and 'No network' in rd)
    print(f'self_test: {len(FAIL)} failure(s)')
    return 1 if FAIL else 0
if __name__ == '__main__': sys.exit(main())
