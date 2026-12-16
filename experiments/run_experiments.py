import csv
import os
import sys
from statistics import mean

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from topology.generators import create_grid, create_random_graph, create_scale_free
from simulation.simulator import run_dynamic_simulation

RESULT_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'results')
os.makedirs(RESULT_DIR, exist_ok=True)


def summarize(rows, experiment, topology, size, failure_type, failure_rate, total_runtime):
    return {
        'experiment': experiment,
        'topology': topology,
        'size': size,
        'failure_type': failure_type,
        'failure_rate': failure_rate,
        'algorithm': rows[0]['algorithm'],
        'update_interval': rows[0].get('update_interval', 1),
        'avg_convergence_time': mean(r['convergence_time'] for r in rows),
        'avg_control_overhead': mean(r['control_overhead'] for r in rows),
        'avg_stability_route_changes': mean(r['stability_route_changes'] for r in rows),
        'avg_delivery_ratio': mean(r['delivery_ratio'] for r in rows),
        'avg_routed_delivery_ratio': mean(r['routed_delivery_ratio'] for r in rows),
        'avg_path_stretch': mean(r['path_stretch'] for r in rows),
        'avg_runtime_seconds_per_step': mean(r['runtime_seconds'] for r in rows),
        'total_runtime_seconds': total_runtime,
    }


def make_graph(topology, size, seed):
    if topology == 'grid':
        return create_grid(max(2, int(size ** 0.5)))
    if topology == 'random':
        return create_random_graph(size, edge_probability=0.15, seed=seed)
    if topology == 'scale_free':
        return create_scale_free(size, m=2, seed=seed)
    raise ValueError(topology)


def add_run(
    summaries,
    details,
    experiment,
    topology,
    size,
    failure_type,
    failure_rate,
    algorithm,
    seed=42,
    steps=10,
    update_interval=1,
    **sim_kwargs,
):
    graph = make_graph(topology, size, seed)
    rows, runtime = run_dynamic_simulation(
        graph,
        algorithm,
        steps=steps,
        edge_fail_prob=failure_rate if failure_type == 'link' else 0.0,
        node_fail_prob=failure_rate if failure_type == 'node' else 0.0,
        recover_prob=0.03,
        seed=seed,
        update_interval=update_interval,
        **sim_kwargs,
    )
    summaries.append(summarize(rows, experiment, topology, size, failure_type, failure_rate, runtime))
    for row in rows:
        full = row.copy()
        full.update({
            'experiment': experiment,
            'topology': topology,
            'size': size,
            'failure_type': failure_type,
            'failure_rate': failure_rate,
        })
        details.append(full)


def run_all():
    algorithms = ['link_state', 'distance_vector']
    summaries = []
    details = []

    for topology in ['grid', 'random', 'scale_free']:
        for algorithm in algorithms:
            add_run(summaries, details, 'topology_effect', topology, 25, 'link', 0.04, algorithm)

    for rate in [0.0, 0.01, 0.05, 0.10]:
        for algorithm in algorithms:
            add_run(summaries, details, 'failure_rate_sweep', 'random', 25, 'link', rate, algorithm)

    for failure_type, rate in [('link', 0.07), ('node', 0.03)]:
        for algorithm in algorithms:
            add_run(summaries, details, 'link_vs_node_failures', 'random', 25, failure_type, rate, algorithm)

    for interval in [1, 2, 4]:
        for algorithm in algorithms:
            add_run(
                summaries,
                details,
                'update_frequency_tradeoff',
                'random',
                25,
                'link',
                0.05,
                algorithm,
                update_interval=interval,
            )

    for size in [16, 25, 50, 100]:
        for algorithm in algorithms:
            add_run(summaries, details, 'scalability', 'random', size, 'link', 0.04, algorithm)

    for algorithm in algorithms:
        add_run(
            summaries,
            details,
            'burst_failure_stress_test',
            'random',
            25,
            'link',
            0.01,
            algorithm,
            steps=12,
            burst_start=4,
            burst_duration=3,
            burst_edge_fail_prob=0.25,
        )

    summary_path = os.path.join(RESULT_DIR, 'summary_results.csv')
    detail_path = os.path.join(RESULT_DIR, 'detailed_step_results.csv')
    with open(summary_path, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(summaries[0].keys()))
        writer.writeheader(); writer.writerows(summaries)
    with open(detail_path, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(details[0].keys()))
        writer.writeheader(); writer.writerows(details)
    print('Experiments completed.')
    print('Summary:', summary_path)
    print('Details:', detail_path)


if __name__ == '__main__':
    run_all()
