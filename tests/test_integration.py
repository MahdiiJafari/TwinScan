import tempfile
import unittest
from pathlib import Path

from src.duplicate_detector import find_exact_duplicates
from src.graph_algorithms import connected_components
from src.graph_builder import build_similarity_graph
from src.scanner import scan_directory
from src.similarity_engine import analyze_text_files
from src.statistics import duplicate_statistics


class IntegrationTests(unittest.TestCase):
    def test_pipeline(self):
        with tempfile.TemporaryDirectory() as d:
            Path(d, "a.txt").write_text("alpha beta gamma", encoding="utf-8")
            Path(d, "b.txt").write_text("alpha beta delta", encoding="utf-8")
            Path(d, "copy.bin").write_bytes(b"same")
            Path(d, "copy2.bin").write_bytes(b"same")
            records = scan_directory(d).files
            dup = find_exact_duplicates(records)
            tokens, errors = analyze_text_files(records)
            graph = build_similarity_graph(tokens, 0.3)
            comps = connected_components(graph["adjacency"])
            self.assertEqual(len(dup), 1)
            self.assertEqual(len(comps), 1)
            self.assertGreater(duplicate_statistics(dup)["recoverable_bytes"], 0)

    def test_gui_module_imports_without_opening_window(self):
        from src.gui import TwinScanApp, launch

        self.assertTrue(callable(launch))
        self.assertTrue(hasattr(TwinScanApp, "scan"))
