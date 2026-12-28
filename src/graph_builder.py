from .similarity_engine import pairwise_similarities

def build_similarity_graph(token_map, threshold: float):
    if not 0 <= threshold <= 1:
        raise ValueError("Threshold must be between 0 and 1.")
    adjacency = {path: set() for path in token_map}
    weights = {}
    scores = pairwise_similarities(token_map)
    for (a, b), score in scores.items():
        if score >= threshold:
            adjacency[a].add(b)
            adjacency[b].add(a)
            weights[(a, b)] = score
    return {"adjacency": adjacency, "weights": weights, "scores": scores}
