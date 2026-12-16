INF = 10**9


def initialize_vectors(graph):
    vectors = {}
    next_hops = {}
    nodes = graph.nodes()
    for node in nodes:
        vectors[node] = {dest: INF for dest in nodes}
        next_hops[node] = {dest: None for dest in nodes}
        vectors[node][node] = 0
        next_hops[node][node] = node
        for neighbor, weight in graph.get_neighbors(node):
            vectors[node][neighbor] = weight
            next_hops[node][neighbor] = neighbor
    return vectors, next_hops


def run_distance_vector(graph, max_rounds=100):
    vectors, next_hops = initialize_vectors(graph)
    nodes = graph.nodes()
    overhead = 0
    convergence_rounds = 0

    for round_idx in range(1, max_rounds + 1):
        changed = False
        old_vectors = {n: vectors[n].copy() for n in nodes}
        for node in nodes:
            for neighbor, link_cost in graph.get_neighbors(node):
                overhead += 1  # one vector update message
                for dest in nodes:
                    candidate = link_cost + old_vectors[neighbor].get(dest, INF)
                    if candidate < vectors[node][dest]:
                        vectors[node][dest] = candidate
                        next_hops[node][dest] = neighbor
                        changed = True
        convergence_rounds = round_idx
        if not changed:
            break
    return next_hops, overhead, convergence_rounds
