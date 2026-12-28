"""Self-test for csv_flow_cases. Run: python3 self_test.py"""

import tempfile
import unittest
from pathlib import Path

import csv_flow_cases


class FindMismatchesTests(unittest.TestCase):
    def test_clean(self):
        rows = [(1, ["a", "b"]), (2, ["1", "2"]), (3, ["3", "4"])]
        self.assertEqual(csv_flow_cases.find_mismatches(rows), [])

    def test_mismatch_line_numbers(self):
        rows = [(1, ["a", "b"]), (2, ["1"]), (3, ["1", "2", "3"]), (4, ["1", "2"])]
        self.assertEqual(csv_flow_cases.find_mismatches(rows), [(2, 2, 1), (3, 2, 3)])

    def test_blank_rows_skipped(self):
        rows = [(1, ["a", "b"]), (2, []), (3, ["1", "2"])]
        self.assertEqual(csv_flow_cases.find_mismatches(rows), [])

    def test_empty_and_header_only(self):
        self.assertEqual(csv_flow_cases.find_mismatches([]), [])
        self.assertEqual(csv_flow_cases.find_mismatches([(1, ["a"])]), [])


class MainTests(unittest.TestCase):
    def _write(self, folder, name, text):
        path = Path(folder) / name
        with path.open("w", newline="", encoding="utf-8") as handle:
            handle.write(text)
        return str(path)

    def test_exit_codes(self):
        with tempfile.TemporaryDirectory() as folder:
            clean = self._write(folder, "clean.csv", "a,b\n1,2\n")
            bad = self._write(folder, "bad.csv", "a,b\n1\n2,3,4\n")
            missing = str(Path(folder) / "missing.csv")
            self.assertEqual(csv_flow_cases.main([clean]), 0)
            self.assertEqual(csv_flow_cases.main([bad]), 1)
            self.assertEqual(csv_flow_cases.main([missing]), 2)

    def test_check_file(self):
        with tempfile.TemporaryDirectory() as folder:
            path = self._write(folder, "x.csv", "a,b,c\n1,2\n")
            self.assertEqual(csv_flow_cases.check_file(path), [(2, 3, 2)])


if __name__ == "__main__":
    unittest.main(verbosity=2)
