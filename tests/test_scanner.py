import tempfile
import unittest
from pathlib import Path

from src.scanner import scan_directory


class ScannerTests(unittest.TestCase):
    def test_empty_folder(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertEqual(scan_directory(d).files, [])

    def test_nested_and_metadata(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "sub"
            p.mkdir()
            f = p / "فارسی.txt"
            f.write_text("سلام", encoding="utf-8")
            result = scan_directory(d)
            self.assertEqual(len(result.files), 1)
            self.assertEqual(result.files[0].size, len("سلام".encode()))

    def test_symlink_skipped(self):
        with tempfile.TemporaryDirectory() as d:
            target = Path(d) / "target.txt"
            target.write_text("x")
            link = Path(d) / "link.txt"
            try:
                link.symlink_to(target)
            except (OSError, NotImplementedError):
                self.skipTest("Symlinks unavailable")
            result = scan_directory(d)
            self.assertEqual(len(result.files), 1)
            self.assertTrue(any("Symbolic link" in e[1] for e in result.errors))

    def test_access_error_is_recorded(self):
        from unittest.mock import patch

        with tempfile.TemporaryDirectory() as d:
            target = Path(d) / "blocked.txt"
            target.write_text("data")
            original_stat = Path.stat

            def controlled_stat(path, *args, **kwargs):
                if path == target:
                    raise PermissionError("permission denied")
                return original_stat(path, *args, **kwargs)

            with patch.object(Path, "stat", controlled_stat):
                result = scan_directory(d)
            self.assertEqual(result.files, [])
            self.assertTrue(any("Access error" in item[1] for item in result.errors))
