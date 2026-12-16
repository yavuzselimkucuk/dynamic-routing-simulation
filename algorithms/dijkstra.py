import heapq


def dijkstra(graph, source):
    distances = {node: float('inf') for node in graph.nodes()}
    previous = {node: None for node in graph.nodes()}
    if source not in distances:
        return distances, {}
    distances[source] = 0
    pq = [(0, source)]
    while pq:
        current_dist, node = heapq.heappop(pq)
        if current_dist > distances[node]:
            continue
        for neighbor, weight in graph.get_neighbors(node):
            new_dist = current_dist + weight
            if new_dist < distances[neighbor]:
                distances[neighbor] = new_dist
                previous[neighbor] = node
                heapq.heappush(pq, (new_dist, neighbor))
    paths = {}
    for node in graph.nodes():
        if distances[node] == float('inf'):
            paths[node] = []
            continue
        path = []
        cur = node
        seen = set()
        while cur is not None and cur not in seen:
            seen.add(cur)
            path.append(cur)
            cur = previous.get(cur)
        path = list(reversed(path))
        paths[node] = path if path and path[0] == source else []
    return distances, paths
