import tempfile
import unittest
from pathlib import Path

from src.scanner import scan_directory
from src.similarity_engine import analyze_text_files, jaccard_similarity
from src.text_preprocessor import TextDecodeError, read_text_tokens, tokenize


class SimilarityTests(unittest.TestCase):
    def test_jaccard_contract(self):
        self.assertEqual(jaccard_similarity(set(), set()), 1)
        self.assertEqual(jaccard_similarity(set(), {"x"}), 0)
        self.assertAlmostEqual(jaccard_similarity({"a", "b"}, {"b", "c"}), 1 / 3)

    def test_persian_english_casefold(self):
        self.assertEqual(tokenize("HELLO hello سلام سلام"), {"hello", "سلام"})

    def test_invalid_utf8_skipped(self):
        with tempfile.TemporaryDirectory() as d:
            Path(d, "bad.txt").write_bytes(b"\xff\xfe")
            tokens, errors = analyze_text_files(scan_directory(d).files)
            self.assertEqual(tokens, {})
            self.assertTrue(any("Invalid UTF-8" in e[1] for e in errors))

    def test_unsupported_extension(self):
        with tempfile.TemporaryDirectory() as d:
            Path(d, "a.csv").write_text("one")
            self.assertEqual(analyze_text_files(scan_directory(d).files)[0], {})
