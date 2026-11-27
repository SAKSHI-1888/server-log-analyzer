import csv
import tempfile
import unittest
from pathlib import Path
from log_analyzer import analyze_file, export_csv, parse_line

class LogAnalyzerTests(unittest.TestCase):
    def test_parse_valid_line(self):
        entry = parse_line("2026-01-15 10:22:31 ERROR Database timed out")
        self.assertIsNotNone(entry)
        self.assertEqual(entry.level, "ERROR")
        self.assertEqual(entry.message, "Database timed out")

    def test_parse_rejects_bad_timestamp_and_level(self):
        self.assertIsNone(parse_line("2026-99-99 10:22:31 ERROR Bad date"))
        self.assertIsNone(parse_line("2026-01-15 10:22:31 TRACE Unknown level"))
        self.assertIsNone(parse_line("not a log line"))

    def test_analyze_counts_and_malformed_lines(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "sample.log"
            path.write_text(
                "2026-01-15 10:22:31 ERROR Database timed out\n"
                "2026-01-15 10:22:32 INFO Started\n"
                "bad line\n", encoding="utf-8"
            )
            report = analyze_file(path)
        self.assertEqual(report["total_entries"], 2)
        self.assertEqual(report["counts"]["ERROR"], 1)
        self.assertEqual(report["malformed_lines"], 1)
        self.assertEqual(report["top_errors"], [("Database timed out", 1)])

    def test_missing_file(self):
        with self.assertRaises(FileNotFoundError):
            analyze_file("missing.log")

    def test_export_csv(self):
        report = {"counts": {"ERROR": 2}, "malformed_lines": 1}
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / "report.csv"
            export_csv(report, output)
            with output.open(newline="", encoding="utf-8") as handle:
                rows = list(csv.reader(handle))
        self.assertEqual(rows[0], ["level", "count"])
        self.assertIn(["ERROR", "2"], rows)
        self.assertIn(["MALFORMED", "1"], rows)

if __name__ == "__main__":
    unittest.main()
