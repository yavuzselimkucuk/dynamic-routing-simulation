import random


class DynamicNetwork:
    def __init__(self, original_graph, seed=42):
        self.original = original_graph.copy()
        self.current = original_graph.copy()
        self.failed_nodes = set()
        self.failed_edges = set()
        self.random = random.Random(seed)

    def step(self, node_fail_prob=0.0, edge_fail_prob=0.05, recover_prob=0.02):
        events = []

        # recover nodes
        for node in list(self.failed_nodes):
            if self.random.random() < recover_prob:
                self.current.add_node(node)
                self.failed_nodes.remove(node)
                events.append(("node_recovered", node))

        # recover edges when both endpoints are active
        for edge in list(self.failed_edges):
            u, v, w = edge
            if self.random.random() < recover_prob and self.current.has_node(u) and self.current.has_node(v):
                self.current.add_edge(u, v, w)
                self.failed_edges.remove(edge)
                events.append(("edge_recovered", (u, v)))

        # fail nodes
        for node in list(self.current.nodes()):
            if self.random.random() < node_fail_prob:
                incident = list(self.current.get_neighbors(node))
                self.current.remove_node(node)
                self.failed_nodes.add(node)
                for neighbor, weight in incident:
                    self.failed_edges.add((min(node, neighbor), max(node, neighbor), weight))
                events.append(("node_failed", node))

        # fail edges
        for u, v, w in list(self.current.edges()):
            if self.random.random() < edge_fail_prob:
                self.current.remove_edge(u, v)
                self.failed_edges.add((min(u, v), max(u, v), w))
                events.append(("edge_failed", (u, v)))

        return events, self.current
