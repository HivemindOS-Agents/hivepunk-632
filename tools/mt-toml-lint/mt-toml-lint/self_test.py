#!/usr/bin/env python3
"""Self-test for toml_check (stdlib only, no network, no args).
Run: python3 self_test.py - exits 0 only if every check passes.
UNTESTED as written: never run locally; host SELFTEST_OUTPUT.md
is sole proof. Fixtures: tempfile only, inside this folder."""
import json
import sys
import tempfile
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
import toml_check as tc  # noqa: E402

CLEAN = 'title = "example"\ncount = 3\npi = 3.5\nflag = true\nwhen = 1979-05-27T07:32:00Z\n[owner]\nname = "Ada"\ntags = ["a", "b"]\n[server.alpha]\nip = "10.0.0.1"\n'
CLEAN2 = '[[items]]\nname = "one"\n[[items]]\nname = "two"\npoint = {x = 1, y = 2}\n'
DUP_KEY = 'name = "first"\nname = "second"\n[owner]\nname = "a"\nname = "b"\n'
DUP_TABLE = '[owner]\nname = "a"\n[owner]\nother = 1\n'
DUP_INLINE = 'point = {x = 1, x = 2}\n'
BAD = 'name = [1, 2\n'
BAD2 = 'name = "unterminated\n'
BAD3 = 'not a toml line\n'


def make_dir():
    return tempfile.TemporaryDirectory(prefix='mt-toml-tmp-', dir=str(BASE))


def write(tmp, rel, text):
    p = Path(tmp, rel)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding='utf-8')
    return p


def t_clean_passes():
    for text in (CLEAN, CLEAN2, '', '# just a comment\n'):
        r = tc.check_text(text)
        assert r == {"ok": True, "problems": [], "top_level_type": "object"}, (text, r)
    v = tc.parse_toml(CLEAN)
    assert v['title'] == 'example' and v['owner']['name'] == 'Ada', v
    assert v['server']['alpha']['ip'] == '10.0.0.1', v
    v2 = tc.parse_toml(CLEAN2)
    assert [i['name'] for i in v2['items']] == ['one', 'two'], v2
    with make_dir() as tmp:
        write(tmp, 'data.toml', CLEAN)
        write(tmp, 'sub/list.toml', CLEAN2)
        assert tc.main([tmp]) == 0
        assert tc.main(['--json', tmp]) == 0
        r = tc.scan_dir(tmp)
        assert r['totals'] == {"clean": 2, "files": 2, "files_with_problems": 0, "problems": 0}, r
        assert [f['file'] for f in r['files']] == ['data.toml', 'sub/list.toml'], r


def t_parse_errors():
    for bad in (BAD, BAD2, BAD3):
        r = tc.check_text(bad)
        assert r['ok'] is False and r['top_level_type'] is None, (bad, r)
        assert len(r['problems']) == 1 and r['problems'][0].startswith('parse: invalid TOML'), (bad, r)
    try:
        tc.parse_toml(BAD)
    except tc.TomlError:
        pass
    else:
        raise AssertionError('expected TomlError')


def t_duplicates():
    r = tc.check_text(DUP_KEY)
    assert r['problems'] == ["duplicate-key: 'name'"], r
    assert r['ok'] is False
    r = tc.check_text(DUP_TABLE)
    assert r['problems'] == ["duplicate-table: 'owner'"], r
    r = tc.check_text(DUP_INLINE)
    assert r['problems'] == ["duplicate-key: 'x'"], r
    assert tc.find_duplicates(DUP_KEY) == ["duplicate-key: 'name'"]
    assert tc.find_duplicates(CLEAN) == []
    assert tc.find_duplicates(CLEAN2) == []
    # same key name in different tables is clean
    assert tc.check_text('[a]\nx = 1\n[b]\nx = 2\n')['ok'] is True


def t_top_level_types():
    assert tc.top_level_type({}) == 'object'
    assert tc.top_level_type({'a': 1}) == 'object'
    assert tc.top_level_type([]) == 'array'
    assert tc.top_level_type('s') == 'string'
    assert tc.top_level_type(1) == 'number'
    assert tc.top_level_type(1.5) == 'number'
    assert tc.top_level_type(True) == 'boolean'
    assert tc.top_level_type(None) == 'null'
    assert tc.lint_text(CLEAN) == ([], 'object')


def t_cli_and_exits():
    with make_dir() as tmp:
        write(tmp, 'bad.toml', DUP_KEY)
        assert tc.main([tmp]) == 1
        assert tc.main(['--json', tmp]) == 1
    assert tc.main([]) == 2
    assert tc.main(['--bogus']) == 2
    assert tc.main(['a', 'b']) == 2
    assert tc.main([str(BASE / 'mt-toml-tmp-missing-xyz')]) == 1


def t_json_shape_stable():
    with make_dir() as tmp:
        write(tmp, 'bad.toml', DUP_KEY)
        write(tmp, 'good.toml', CLEAN)
        r = tc.scan_dir(tmp)
        obj = json.loads(json.dumps(r, sort_keys=True))
        assert list(obj.keys()) == ['files', 'totals']
        assert list(obj['files'][0].keys()) == ['file', 'ok', 'problems', 'top_level_type']
        assert obj['files'][0]['file'] == 'bad.toml' and obj['files'][0]['ok'] is False
        assert obj['files'][1]['ok'] is True
        assert obj['totals']['problems'] == 1 and obj['totals']['clean'] == 1
        assert tc.scan_dir(tmp) == r


def t_readme_goal_and_no_network():
    for name in ('README.md', 'GOAL.md'):
        text = (BASE / name).read_text(encoding='utf-8')
        for token in ('UNTESTED', 'python3 self_test.py', 'toml_check.py', 'Usage'):
            assert token in text, (name, token)
    banned = ['url' + 'lib', 'requ' + 'ests', 'sock' + 'et', 'ht' + 'tp.client',
              'import tom' + 'li2', 'from tom' + 'l2']
    # stdlib tomllib is required and allowed; ban anything else network-y
    for fname in ('toml_check.py', 'self_test.py'):
        src = (BASE / fname).read_text(encoding='utf-8')
        for bad in banned:
            assert bad not in src, (fname, bad)
    assert 'import tomllib' in (BASE / 'toml_check.py').read_text(encoding='utf-8')
    assert 'TemporaryDirectory' in (BASE / 'self_test.py').read_text(encoding='utf-8')


TESTS = [t_clean_passes, t_parse_errors, t_duplicates, t_top_level_types,
         t_cli_and_exits, t_json_shape_stable, t_readme_goal_and_no_network]


def main():
    failed = 0
    for t in TESTS:
        try:
            t()
            print('PASS ' + t.__name__.replace('t_', '', 1))
        except Exception as exc:
            failed += 1
            print('FAIL %s: %r' % (t.__name__, exc))
    print('self_test: %d check(s), %d failed' % (len(TESTS), failed))
    return 0 if failed == 0 else 1


if __name__ == '__main__':
    raise SystemExit(main())
