import time
from algorithms.link_state import run_link_state
from algorithms.distance_vector import run_distance_vector
from simulation.dynamic_network import DynamicNetwork
from simulation.metrics import (
    table_changes,
    delivery_ratio,
    average_shortest_path,
    path_stretch,
    routed_delivery_ratio,
)


def _compute_routes(graph, algorithm):
    if algorithm == 'link_state':
        table, overhead = run_link_state(graph)
        convergence_time = 1
    elif algorithm == 'distance_vector':
        table, overhead, convergence_time = run_distance_vector(graph)
    else:
        raise ValueError("algorithm must be link_state or distance_vector")
    return table, overhead, convergence_time


def run_dynamic_simulation(
    base_graph,
    algorithm,
    steps=30,
    node_fail_prob=0.0,
    edge_fail_prob=0.05,
    recover_prob=0.02,
    seed=42,
    update_interval=1,
    burst_start=None,
    burst_duration=0,
    burst_edge_fail_prob=None,
    burst_node_fail_prob=None,
):
    """Run a dynamic routing experiment.

    update_interval=1 models immediate routing updates at every step. Larger
    values model periodic updates and may leave routing tables stale between
    recomputations. burst_* parameters temporarily increase failure rates for
    stress testing.
    """
    dynamic = DynamicNetwork(base_graph, seed=seed)
    previous_table = None
    current_table = None
    rows = []
    start = time.perf_counter()

    for t in range(steps):
        in_burst = burst_start is not None and burst_start <= t < burst_start + burst_duration
        current_edge_fail_prob = burst_edge_fail_prob if in_burst and burst_edge_fail_prob is not None else edge_fail_prob
        current_node_fail_prob = burst_node_fail_prob if in_burst and burst_node_fail_prob is not None else node_fail_prob

        events, graph = dynamic.step(
            node_fail_prob=current_node_fail_prob,
            edge_fail_prob=current_edge_fail_prob,
            recover_prob=recover_prob,
        )

        should_update = current_table is None or (update_interval <= 1) or (t % update_interval == 0)
        algo_start = time.perf_counter()
        if should_update:
            current_table, overhead, convergence_time = _compute_routes(graph, algorithm)
        else:
            overhead, convergence_time = 0, 0
        algo_runtime = time.perf_counter() - algo_start

        rows.append({
            'step': t,
            'algorithm': algorithm,
            'events': len(events),
            'active_nodes': len(graph.nodes()),
            'active_edges': graph.edge_count(),
            'convergence_time': convergence_time if events or should_update else 0,
            'control_overhead': overhead,
            'stability_route_changes': table_changes(previous_table, current_table),
            'delivery_ratio': delivery_ratio(graph),
            'routed_delivery_ratio': routed_delivery_ratio(graph, current_table),
            'avg_shortest_path': average_shortest_path(graph),
            'path_stretch': path_stretch(graph, current_table),
            'runtime_seconds': algo_runtime,
            'routing_updated': int(should_update),
            'update_interval': update_interval,
            'burst_active': int(in_burst),
        })
        previous_table = current_table.copy() if isinstance(current_table, dict) else current_table
    return rows, time.perf_counter() - start
