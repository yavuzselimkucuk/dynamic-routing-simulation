from algorithms.dijkstra import dijkstra


def run_link_state(graph):
    tables = {}
    overhead = 0
    for node in graph.nodes():
        overhead += graph.edge_count()  # flooding LSAs approximation
        _, paths = dijkstra(graph, node)
        table = {}
        for dest, path in paths.items():
            if not path:
                table[dest] = None
            elif len(path) == 1:
                table[dest] = node
            else:
                table[dest] = path[1]
        tables[node] = table
    return tables, overhead
