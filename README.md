# Dynamic Routing Simulation under Network Failures

**Author:** Yavuz Selim Kucuk — University of Luxembourg (Bachelor Semester Project S2, 2025/26)  
Project: Simulation and Analysis of Routing Algorithms under Dynamic Network Failures

This project implements a dynamic network routing simulator and compares Link-State routing with Distance-Vector routing under topology changes.

## Components

- Grid, random graph and scale-free topology generators
- Random link failures, random node failures, recoveries and burst failures
- Link-State routing using Dijkstra shortest paths and flooding-overhead approximation
- Distance-Vector routing using Bellman-Ford-style neighbour vector updates
- Metrics: convergence time, control overhead, route stability, delivery ratio, routed delivery under stale tables, path stretch and runtime
- Experiments: topology effect, failure-rate sweep, link vs node failures, update-frequency trade-off, scalability and burst failures

## Source layout

```text
graph/
topology/
algorithms/
simulation/
experiments/
results/
main.py
requirements.txt
```

## Reproduction instructions

Run from the project root:

```bash
pip install -r requirements.txt
python main.py
python experiments/run_experiments.py
python experiments/plot_results.py
```

The experiments use fixed random seeds by default.

## Results preview

![Scalability comparison](figures/scalability.svg)

[Original scalability measurements (selected CSV columns)](results/scalability-preview.csv). The figure uses the archived experiment results; it is not a new experiment.

## Repository status

Private academic portfolio repository. The original Python simulator and experiment scripts are included. The [original archived summary CSV](results/summary_results.csv) is included. Per-step CSV data and original PNG plots are pending import; the preview above is available now. Publication is subject to academic sharing approval.
