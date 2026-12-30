"""Self-test for jsonl_flow_cases: embedded strings only, sibling import only."""

import unittest

import jsonl_flow_cases


class ValidateTests(unittest.TestCase):
    def test_clean(self):
        text = '{"a": 1}\n[1, 2]\n"hi"\n42\ntrue\nnull'
        self.assertEqual(jsonl_flow_cases.validate_text(text), [])

    def test_bad_line_numbers(self):
        text = '{"a": 1}\nnot json\n{"b": 2}\n{bad}'
        bad = jsonl_flow_cases.validate_text(text)
        self.assertEqual([n for n, m in bad], [2, 4])
        for number, message in bad:
            self.assertTrue(message)

    def test_validate_lines(self):
        bad = jsonl_flow_cases.validate_lines(['{"x": 1}', ''])
        self.assertEqual([n for n, m in bad], [2])

    def test_empty_text_is_clean(self):
        self.assertEqual(jsonl_flow_cases.validate_text(''), [])

    def test_all_bad(self):
        bad = jsonl_flow_cases.validate_text('nope\nalso nope')
        self.assertEqual(len(bad), 2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
