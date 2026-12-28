import unittest

from src.graph_algorithms import bfs_order, connected_components
from src.graph_builder import build_similarity_graph


class GraphTests(unittest.TestCase):
    def test_isolated_and_components(self):
        graph = {"a": {"b"}, "b": {"a"}, "c": set()}
        self.assertEqual(
            {frozenset(x) for x in connected_components(graph)},
            {frozenset({"a", "b"}), frozenset({"c"})},
        )

    def test_threshold_zero_and_one(self):
        tokens = {"a": {"x"}, "b": {"y"}, "c": {"x"}}
        zero = build_similarity_graph(tokens, 0)
        one = build_similarity_graph(tokens, 1)
        self.assertEqual(len(zero["weights"]), 3)
        self.assertEqual(len(one["weights"]), 1)
        self.assertIn("b", one["adjacency"])

    def test_threshold_update(self):
        tokens = {"a": {"x", "y"}, "b": {"x"}, "c": {"z"}}
        low = build_similarity_graph(tokens, 0.3)
        high = build_similarity_graph(tokens, 0.8)
        self.assertEqual(len(connected_components(low["adjacency"])), 2)
        self.assertEqual(len(connected_components(high["adjacency"])), 3)

    def test_bfs(self):
        graph = {"a": {"b", "c"}, "b": {"a"}, "c": {"a"}, "d": set()}
        self.assertEqual(set(bfs_order(graph, "a")), {"a", "b", "c"})
