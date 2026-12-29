import tempfile
import unittest
from pathlib import Path

import tsv_flow_cases


class CheckTextTests(unittest.TestCase):
    def test_clean(self):
        text = "name\tage\tcity\nAnn\t30\tLeeds\nBob\t41\tYork\n"
        self.assertEqual(tsv_flow_cases.check_text(text), [])

    def test_mismatches_with_line_numbers(self):
        text = "name\tage\tcity\nAnn\t30\nBob\t41\tYork\textra\nCid\t22\tHull\n"
        self.assertEqual(tsv_flow_cases.check_text(text), [(2, 3, 2), (3, 3, 4)])

    def test_blank_lines_skipped(self):
        text = "a\tb\n1\t2\n\n3\t4\n"
        self.assertEqual(tsv_flow_cases.check_text(text), [])

    def test_empty_and_header_only(self):
        self.assertEqual(tsv_flow_cases.check_text(""), [])
        self.assertEqual(tsv_flow_cases.check_text("a\tb\tc\n"), [])

    def test_quoted_tab_counts_as_one_field(self):
        text = "a\tb\n\"x\ty\"\t2\n"
        self.assertEqual(tsv_flow_cases.check_text(text), [])


class MainTests(unittest.TestCase):
    def run_main_on_text(self, text):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "sample.tsv"
            path.write_text(text, encoding="utf-8")
            return tsv_flow_cases.main([str(path)])

    def test_main_clean_exit_0(self):
        self.assertEqual(self.run_main_on_text("a\tb\n1\t2\n"), 0)

    def test_main_mismatch_exit_1(self):
        self.assertEqual(self.run_main_on_text("a\tb\n1\n"), 1)

    def test_main_missing_file_exit_2(self):
        with tempfile.TemporaryDirectory() as folder:
            missing = str(Path(folder) / "nope.tsv")
            self.assertEqual(tsv_flow_cases.main([missing]), 2)

    def test_main_usage_error_exit_2(self):
        with self.assertRaises(SystemExit) as caught:
            tsv_flow_cases.main([])
        self.assertEqual(caught.exception.code, 2)


unittest.main(verbosity=2)
