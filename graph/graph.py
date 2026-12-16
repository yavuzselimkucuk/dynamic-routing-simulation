import copy

class Graph:
    def __init__(self):
        self.adj = {}

    def add_node(self, node):
        if node not in self.adj:
            self.adj[node] = {}

    def add_edge(self, u, v, weight=1):
        if u == v:
            return
        self.add_node(u)
        self.add_node(v)
        self.adj[u][v] = weight
        self.adj[v][u] = weight

    def remove_edge(self, u, v):
        if u in self.adj and v in self.adj[u]:
            del self.adj[u][v]
        if v in self.adj and u in self.adj[v]:
            del self.adj[v][u]

    def remove_node(self, node):
        if node not in self.adj:
            return
        for neighbor in list(self.adj[node].keys()):
            self.remove_edge(node, neighbor)
        del self.adj[node]

    def get_neighbors(self, node):
        return self.adj.get(node, {}).items()

    def nodes(self):
        return list(self.adj.keys())

    def edges(self):
        seen = set()
        result = []
        for u in self.adj:
            for v, w in self.adj[u].items():
                key = tuple(sorted((u, v)))
                if key not in seen:
                    seen.add(key)
                    result.append((u, v, w))
        return result

    def has_node(self, node):
        return node in self.adj

    def has_edge(self, u, v):
        return u in self.adj and v in self.adj[u]

    def copy(self):
        g = Graph()
        g.adj = copy.deepcopy(self.adj)
        return g

    def edge_count(self):
        return len(self.edges())
