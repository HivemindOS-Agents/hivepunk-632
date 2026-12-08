#!/usr/bin/env python3
"""Self-test for line_stats (stdlib only, no network, no arguments).
Run: python3 self_test.py - exits 0 only if every check passes.
UNTESTED as written: never run locally; host SELFTEST_OUTPUT.md is sole proof.
Fixtures: tempfile only, inside this folder."""
import json
import sys
import tempfile
from pathlib import Path

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))
import line_stats as ls  # noqa: E402

SAMPLE = '# comment\n\nimport os\n\ndef foo():\n    return 1\n\nclass Bar:\n    pass\n'
EXPECTED = {'total': 9, 'code': 5, 'blank': 3, 'comment': 1,
            'functions': 1, 'classes': 1, 'error': ''}


def make_dir():
    return tempfile.TemporaryDirectory(prefix='mt-code-tmp-', dir=str(BASE))


def t_sample_counts_exact():
    assert ls.analyze_text(SAMPLE) == EXPECTED, ls.analyze_text(SAMPLE)


def t_dir_totals_and_sorted_files():
    with make_dir() as tmp:
        Path(tmp, 'b.py').write_text(SAMPLE, encoding='utf-8')
        Path(tmp, 'a.py').write_text('x = 1\n', encoding='utf-8')
        result = ls.analyze_dir(tmp)
        assert [f['file'] for f in result['files']] == ['a.py', 'b.py']
        assert result['totals']['files'] == 2
        assert result['totals']['total'] == 10, result['totals']
        assert result['totals']['functions'] == 1
        assert result['totals']['classes'] == 1
        assert ls.main([tmp]) == 0
        assert ls.main(['--json', tmp]) == 0


def t_syntax_error_reported_not_guessed():
    stats = ls.analyze_text('def broken(:\n')
    assert stats['total'] == 1 and stats['functions'] == 0
    assert stats['error'].startswith('SyntaxError:'), stats


def t_empty_dir_and_cli_errors():
    with make_dir() as tmp:
        result = ls.analyze_dir(tmp)
        assert result == {'files': [], 'totals': {'files': 0, 'total': 0, 'code': 0,
            'blank': 0, 'comment': 0, 'functions': 0, 'classes': 0, 'errors': 0}}
    assert ls.main([]) == 2
    missing = str(BASE / 'mt-code-tmp-missing-xyz')
    assert not Path(missing).exists()
    assert ls.main([missing]) == 1


def t_json_shape_stable():
    with make_dir() as tmp:
        Path(tmp, 'a.py').write_text(SAMPLE, encoding='utf-8')
        obj = json.loads(json.dumps(ls.analyze_dir(tmp), sort_keys=True))
        assert obj['files'][0]['total'] == 9
        assert obj['totals']['code'] == 5


def t_empty_text_zero():
    assert ls.analyze_text('') == {'total': 0, 'code': 0, 'blank': 0, 'comment': 0,
                                   'functions': 0, 'classes': 0, 'error': ''}


def t_readme_and_goal_record_usage_and_untested():
    for name in ('README.md', 'GOAL.md'):
        text = (BASE / name).read_text(encoding='utf-8')
        for token in ('UNTESTED', 'python3 self_test.py', 'line_stats.py'):
            assert token in text, (name, token)


def t_no_network_tokens_in_tool():
    src = (BASE / 'line_stats.py').read_text(encoding='utf-8')
    for bad in ('url' + 'lib', 'requ' + 'ests', 'ht' + 'tp://', 'ht' + 'tps://', 'sock' + 'et'):
        assert bad not in src, bad
    own = (BASE / 'self_test.py').read_text(encoding='utf-8')
    assert 'TemporaryDirectory' in own
    for bad in ('url' + 'lib', 'requ' + 'ests', 'ht' + 'tp://', 'ht' + 'tps://', 'sock' + 'et'):
        assert bad not in own, bad


TESTS = [t_sample_counts_exact, t_dir_totals_and_sorted_files,
         t_syntax_error_reported_not_guessed, t_empty_dir_and_cli_errors,
         t_json_shape_stable, t_empty_text_zero,
         t_readme_and_goal_record_usage_and_untested, t_no_network_tokens_in_tool]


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
