from topology.generators import create_random_graph
from simulation.simulator import run_dynamic_simulation


if __name__ == '__main__':
    graph = create_random_graph(30, edge_probability=0.15, seed=42)

    for algorithm in ['link_state', 'distance_vector']:
        rows, runtime = run_dynamic_simulation(
            graph,
            algorithm,
            steps=10,
            edge_fail_prob=0.05,
            node_fail_prob=0.01,
            recover_prob=0.03,
            seed=42,
        )
        print('\nAlgorithm:', algorithm)
        print('Total runtime:', round(runtime, 6), 'seconds')
        print('Last step metrics:')
        print(rows[-1])
