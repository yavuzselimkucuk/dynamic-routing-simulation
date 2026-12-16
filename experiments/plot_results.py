import csv
import os
import sys

try:
    import matplotlib.pyplot as plt
except ImportError:
    print('matplotlib is required for plots: pip install matplotlib')
    sys.exit(1)

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULT_DIR = os.path.join(BASE, 'results')
SUMMARY = os.path.join(RESULT_DIR, 'summary_results.csv')
DETAILS = os.path.join(RESULT_DIR, 'detailed_step_results.csv')


def read_csv(path):
    with open(path, newline='') as f:
        return list(csv.DictReader(f))


def plot_scalability(rows):
    data = [r for r in rows if r['experiment'] == 'scalability']
    for algorithm in sorted(set(r['algorithm'] for r in data)):
        subset = sorted([r for r in data if r['algorithm'] == algorithm], key=lambda x: int(x['size']))
        plt.plot([int(r['size']) for r in subset], [float(r['total_runtime_seconds']) for r in subset], marker='o', label=algorithm)
    plt.xlabel('Network size (nodes)')
    plt.ylabel('Total runtime (seconds)')
    plt.title('Scalability: runtime vs network size')
    plt.legend(); plt.tight_layout()
    plt.savefig(os.path.join(RESULT_DIR, 'scalability_runtime.png'))
    plt.close()


def plot_failure_rate(rows):
    data = [r for r in rows if r['experiment'] == 'failure_rate_sweep']
    for algorithm in sorted(set(r['algorithm'] for r in data)):
        subset = sorted([r for r in data if r['algorithm'] == algorithm], key=lambda x: float(x['failure_rate']))
        plt.plot([float(r['failure_rate']) for r in subset], [float(r['avg_delivery_ratio']) for r in subset], marker='o', label=algorithm)
    plt.xlabel('Link failure probability')
    plt.ylabel('Average delivery ratio')
    plt.title('Failure rate sweep')
    plt.legend(); plt.tight_layout()
    plt.savefig(os.path.join(RESULT_DIR, 'failure_rate_delivery.png'))
    plt.close()


def plot_path_stretch(rows):
    data = [r for r in rows if r['experiment'] == 'update_frequency_tradeoff']
    for algorithm in sorted(set(r['algorithm'] for r in data)):
        subset = sorted([r for r in data if r['algorithm'] == algorithm], key=lambda x: int(x['update_interval']))
        plt.plot([int(r['update_interval']) for r in subset], [float(r['avg_path_stretch']) for r in subset], marker='o', label=algorithm)
    plt.xlabel('Routing update interval (simulation steps)')
    plt.ylabel('Average path stretch')
    plt.title('Update frequency tradeoff: path stretch')
    plt.legend(); plt.tight_layout()
    plt.savefig(os.path.join(RESULT_DIR, 'update_interval_path_stretch.png'))
    plt.close()


def plot_overhead(rows):
    data = [r for r in rows if r['experiment'] == 'topology_effect']
    labels = [r['topology'] + '-' + r['algorithm'] for r in data]
    plt.figure(figsize=(10, 5))
    plt.bar(labels, [float(r['avg_control_overhead']) for r in data])
    plt.xticks(rotation=45, ha='right')
    plt.ylabel('Average control overhead')
    plt.title('Control overhead by topology and algorithm')
    plt.tight_layout()
    plt.savefig(os.path.join(RESULT_DIR, 'topology_overhead.png'))
    plt.close()


def plot_burst(details):
    data = [r for r in details if r['experiment'] == 'burst_failure_stress_test']
    for algorithm in sorted(set(r['algorithm'] for r in data)):
        subset = sorted([r for r in data if r['algorithm'] == algorithm], key=lambda x: int(x['step']))
        plt.plot([int(r['step']) for r in subset], [float(r['delivery_ratio']) for r in subset], marker='o', label=algorithm)
    plt.xlabel('Simulation step')
    plt.ylabel('Delivery ratio')
    plt.title('Burst failure stress test')
    plt.legend(); plt.tight_layout()
    plt.savefig(os.path.join(RESULT_DIR, 'burst_failure_delivery.png'))
    plt.close()


if __name__ == '__main__':
    rows = read_csv(SUMMARY)
    details = read_csv(DETAILS)
    plot_scalability(rows)
    plot_failure_rate(rows)
    plot_overhead(rows)
    plot_path_stretch(rows)
    plot_burst(details)
    print('Plots saved in results/')
