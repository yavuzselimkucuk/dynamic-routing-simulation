from algorithms.dijkstra import dijkstra


def table_changes(previous, current):
    if previous is None:
        return 0
    changes = 0
    for node in set(previous.keys()) | set(current.keys()):
        old_table = previous.get(node, {})
        new_table = current.get(node, {})
        for dest in set(old_table.keys()) | set(new_table.keys()):
            if old_table.get(dest) != new_table.get(dest):
                changes += 1
    return changes


def _sample_nodes(nodes, limit=25):
    return nodes if len(nodes) <= limit else nodes[:limit]


def delivery_ratio(graph):
    nodes = graph.nodes()
    sample = _sample_nodes(nodes)
    if len(nodes) < 2:
        return 1.0
    reachable = 0
    total = 0
    for source in sample:
        distances, _ = dijkstra(graph, source)
        for dest in nodes:
            if source != dest:
                total += 1
                if distances.get(dest, float('inf')) < float('inf'):
                    reachable += 1
    return reachable / total if total else 1.0


def average_shortest_path(graph):
    nodes = graph.nodes()
    sample = _sample_nodes(nodes)
    lengths = []
    for source in sample:
        distances, _ = dijkstra(graph, source)
        for dest, dist in distances.items():
            if source != dest and dist < float('inf'):
                lengths.append(dist)
    return sum(lengths) / len(lengths) if lengths else 0


def _route_length_from_next_hops(graph, routing_table, source, dest, max_hops=None):
    """Follow next-hop entries and return the realised route length.

    None is returned if the route is missing, stale, broken by a failed link,
    or loops. This makes the path-stretch metric sensitive to stale routing
    tables produced by periodic updates.
    """
    if source == dest:
        return 0
    if source not in routing_table or not graph.has_node(source) or not graph.has_node(dest):
        return None
    max_hops = max_hops or max(1, len(graph.nodes()) + 1)
    current = source
    visited = {source}
    length = 0
    for _ in range(max_hops):
        next_hop = routing_table.get(current, {}).get(dest)
        if next_hop is None or not graph.has_edge(current, next_hop):
            return None
        edge_weight = dict(graph.get_neighbors(current))[next_hop]
        length += edge_weight
        current = next_hop
        if current == dest:
            return length
        if current in visited:
            return None
        visited.add(current)
    return None


def path_stretch(graph, routing_table):
    """Average route_length / true_shortest_length over reachable node pairs.

    If a pair is connected in the current topology but the routing table cannot
    realise a valid route, the pair is excluded from the average and reflected
    separately through the routed_delivery_ratio metric.
    """
    nodes = graph.nodes()
    sample = _sample_nodes(nodes)
    stretches = []
    for source in sample:
        shortest_distances, _ = dijkstra(graph, source)
        for dest in nodes:
            true_dist = shortest_distances.get(dest, float('inf'))
            if source == dest or true_dist == float('inf') or true_dist == 0:
                continue
            realised = _route_length_from_next_hops(graph, routing_table, source, dest)
            if realised is not None:
                stretches.append(realised / true_dist)
    return sum(stretches) / len(stretches) if stretches else 0


def routed_delivery_ratio(graph, routing_table):
    """Fraction of currently connected source-destination pairs with a valid route."""
    nodes = graph.nodes()
    sample = _sample_nodes(nodes)
    connected_pairs = 0
    valid_routes = 0
    for source in sample:
        shortest_distances, _ = dijkstra(graph, source)
        for dest in nodes:
            if source == dest:
                continue
            if shortest_distances.get(dest, float('inf')) < float('inf'):
                connected_pairs += 1
                if _route_length_from_next_hops(graph, routing_table, source, dest) is not None:
                    valid_routes += 1
    return valid_routes / connected_pairs if connected_pairs else 1.0
