def duplicate_statistics(groups):
    duplicate_files = sum(len(group["files"]) for group in groups)
    recoverable = sum(group["size"] * (len(group["files"]) - 1) for group in groups)
    return {
        "duplicate_groups": len(groups),
        "duplicate_files": duplicate_files,
        "extra_duplicate_bytes": recoverable,
        "recoverable_bytes": recoverable,
    }

def graph_statistics(graph, components, comparison_count):
    adjacency = graph["adjacency"]
    vertices = len(adjacency)
    edges = len(graph["weights"])
    density = (2 * edges / (vertices * (vertices - 1))) if vertices > 1 else 0.0
    return {"vertices": vertices, "edges": edges,
            "components": len(components), "density": density,
            "pairwise_comparisons": comparison_count}

def format_bytes(size):
    value = float(size)
    for unit in ("B", "KB", "MB", "GB"):
        if value < 1024 or unit == "GB":
            return f"{value:.2f} {unit}"
        value /= 1024
