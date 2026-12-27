from collections import deque


def connected_components(adjacency):
    """BFS connected components in O(V+E), including isolated vertices."""
    visited, components = set(), []
    for start in adjacency:
        if start in visited:
            continue
        queue = deque([start])
        visited.add(start)
        component = []
        while queue:
            vertex = queue.popleft()
            component.append(vertex)
            for neighbor in adjacency.get(vertex, ()):
                if neighbor not in visited:
                    visited.add(neighbor)
                    queue.append(neighbor)
        components.append(component)
    return components


def bfs_order(adjacency, start):
    if start not in adjacency:
        return []
    visited, order = {start}, []
    queue = deque([start])
    while queue:
        vertex = queue.popleft()
        order.append(vertex)
        for neighbor in adjacency.get(vertex, ()):
            if neighbor not in visited:
                visited.add(neighbor)
                queue.append(neighbor)
    return order
