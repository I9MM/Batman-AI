# M5 Experiment Protocol

## Algorithms
- Backtracking Search (Warnsdorff mode)
- Backtracking Search (Plain mode, limited to n <= 6)
- Genetic Algorithm (GA)
- Memetic Algorithm (MA)

## Default configuration (CLI) vs. Executed Report Benchmark
- **Script CLI defaults (`run_m5_benchmarks.py`):**
  - Board sizes: 5, 6, and 8 | Runs: 20 | GA/MA population: 100, generations: 500.
- **Executed Report Benchmark (`m5_algorithm_benchmark.csv` / Table 6 in Final Report):**
  - Board sizes: 5, 6, 8, 10, 12, and 16 (Plain Backtracking limited to n <= 6)
  - Start square: (0, 0)
  - Runs per algorithm and board size: 3 (pilot comparison; parameter studies use 5 seeds)
  - Random seed for run `k` on board `n`: `42000 + 100*n + k`
  - GA/MA population size: 50 | GA/MA generation limit: 200
  - Backtracking timeout: 10 seconds; node limit: 1,000,000.

The CLI defaults target intensive runs on small boards (5, 6, 8), whereas the 60-run report dataset uses `pop=50, gen=200, trials=3` so that board sizes up to 16x16 can be evaluated practically under equal conditions.


## Recorded metrics
Algorithm, board size, start square, seed, run ID, success, independent tour validity, execution time, iterations, nodes expanded (Backtracking only), generations (GA/MA), final fitness, best fitness, visited count, coverage percentage, and solver message.

## Validation rules
Every successful result is independently checked with the project's `is_valid_tour`. Partial paths are checked for bounds, uniqueness, correct starting square, and legal consecutive knight moves. A solver reporting success with an invalid complete tour aborts the benchmark.

## Commands
From the repository root:

```bash
python experiments/run_m5_benchmarks.py
python experiments/analyze_m5_results.py
python experiments/m5_extended_analysis.py
```

For a short smoke run:

```bash
python experiments/run_m5_benchmarks.py --board-sizes 5 --trials 1 --population-size 10 --generations 3
```

The runner writes `experiments/results/m5_algorithm_benchmark.csv`; the analyzer writes `m5_summary.csv` and comparison charts in the same results folder.


## Additional Experimental Controls

The notebook experiment design may explore three starting positions for each selected board size.

However, the final standardized benchmark uses a single starting position, (0, 0), for all runs to ensure consistent comparisons across algorithms.

The benchmark runner accepts one start square per invocation. Additional experiments using different starting positions should be stored separately or aggregated while preserving the `start_position` and `random_seed` fields.

Results from different configurations must not be combined without recording their experimental settings.
