import random
from graph.graph import Graph


def create_grid(n):
    graph = Graph()
    def node_id(i, j):
        return i * n + j
    for i in range(n):
        for j in range(n):
            u = node_id(i, j)
            graph.add_node(u)
            if i + 1 < n:
                graph.add_edge(u, node_id(i + 1, j))
            if j + 1 < n:
                graph.add_edge(u, node_id(i, j + 1))
    return graph


def create_random_graph(num_nodes, edge_probability=0.15, seed=None):
    if seed is not None:
        random.seed(seed)
    graph = Graph()
    for i in range(num_nodes):
        graph.add_node(i)
    for i in range(num_nodes):
        for j in range(i + 1, num_nodes):
            if random.random() < edge_probability:
                graph.add_edge(i, j)
    for i in range(num_nodes - 1):
        if not graph.has_edge(i, i + 1):
            graph.add_edge(i, i + 1)
    return graph


def create_scale_free(num_nodes, m=2, seed=None):
    if seed is not None:
        random.seed(seed)
    graph = Graph()
    for i in range(num_nodes):
        graph.add_node(i)
    if num_nodes <= 1:
        return graph
    for new_node in range(1, num_nodes):
        existing = list(range(new_node))
        weights = [max(1, len(list(graph.get_neighbors(node)))) for node in existing]
        chosen = set()
        while len(chosen) < min(m, len(existing)):
            chosen.add(random.choices(existing, weights=weights, k=1)[0])
        for old_node in chosen:
            graph.add_edge(new_node, old_node)
    return graph
