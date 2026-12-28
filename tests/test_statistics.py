import unittest

from src.statistics import duplicate_statistics, graph_statistics


class StatisticsTests(unittest.TestCase):
    def test_recoverable_space(self):
        groups = [{"size": 100, "files": [1, 2, 3]}, {"size": 20, "files": [4, 5]}]
        result = duplicate_statistics(groups)
        self.assertEqual(result["recoverable_bytes"], 220)
        self.assertEqual(result["duplicate_groups"], 2)
        self.assertEqual(result["duplicate_files"], 5)

    def test_graph_stats(self):
        graph = {
            "adjacency": {"a": {"b"}, "b": {"a"}, "c": set()},
            "weights": {("a", "b"): 0.5},
        }
        result = graph_statistics(graph, [["a", "b"], ["c"]], 3)
        self.assertEqual(result["vertices"], 3)
        self.assertEqual(result["edges"], 1)
        self.assertAlmostEqual(result["density"], 1 / 3)
