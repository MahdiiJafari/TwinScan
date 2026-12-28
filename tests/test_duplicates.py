import tempfile
import unittest
from pathlib import Path

from src.duplicate_detector import find_exact_duplicates
from src.scanner import scan_directory


class DuplicateTests(unittest.TestCase):
    def test_different_names_and_empty_files(self):
        with tempfile.TemporaryDirectory() as d:
            Path(d, "a.bin").write_bytes(b"")
            Path(d, "b.bin").write_bytes(b"")
            Path(d, "c.bin").write_bytes(b"other")
            groups = find_exact_duplicates(scan_directory(d).files)
            self.assertEqual(len(groups), 1)
            self.assertEqual(len(groups[0]["files"]), 2)

    def test_same_name_different_content(self):
        with tempfile.TemporaryDirectory() as d:
            a, b = Path(d, "a"), Path(d, "b")
            a.mkdir()
            b.mkdir()
            (a / "same.txt").write_text("one")
            (b / "same.txt").write_text("two")
            self.assertEqual(find_exact_duplicates(scan_directory(d).files), [])
