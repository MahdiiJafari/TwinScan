import matplotlib
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
import networkx as nx

def draw_similarity_graph(parent, graph, selected_component=None):
    """NetworkX is used only for spring layout; all graph analysis is custom."""
    adjacency, weights = graph["adjacency"], graph["weights"]
    figure, axis = plt.subplots(figsize=(8, 5))
    layout_graph = nx.Graph()
    layout_graph.add_nodes_from(adjacency)
    layout_graph.add_edges_from(weights)
    positions = nx.spring_layout(layout_graph, seed=17) if adjacency else {}
    nodes = list(adjacency)
    colors = []
    for node in nodes:
        if selected_component is None:
            colors.append("#4C78A8")
        else:
            colors.append("#F58518" if node in selected_component else "#B8C2CC")
    nx.draw_networkx_nodes(layout_graph, positions, node_color=colors,
                           node_size=450, ax=axis)
    nx.draw_networkx_edges(layout_graph, positions, width=1.5, ax=axis)
    nx.draw_networkx_labels(layout_graph, positions,
                            labels={node: str(i + 1) for i, node in enumerate(nodes)},
                            font_size=8, ax=axis)
    nx.draw_networkx_edge_labels(layout_graph, positions,
        edge_labels={edge: f"{weight:.2f}" for edge, weight in weights.items()},
        font_size=7, ax=axis)
    axis.set_title("Similarity graph (node labels map to file order)")
    axis.axis("off")
    figure.tight_layout()
    return figure
