# M5 Testing Report

## 1. Scope

M5 quality checks cover:

- Board utilities and tour validation.
- Backtracking algorithm testing.
- Genetic Algorithm (GA) and Memetic Algorithm (MA) integration contracts.
- Benchmark data validation.
- Notebook structure and execution.
- Generated experiment results and analysis files.
- Extended statistical analysis and visualization.

## 2. Execution Environment

- Operating System: Windows
- Python Version: 3.11
- Working Branch: dev
- Testing Framework: pytest

The tests and benchmarks were executed using the integrated implementations available on the dev branch.

## 3. Automated Testing

### Test Command

```bash
py -3.11 -m pytest -q
```

### Test Results

**84 tests passed, with 18 subtests passed.**

No test failures were reported.

These results confirm that the tested project components and integration contracts passed the automated quality checks.

## 4. Benchmark Testing

### Smoke Test Command

```bash
py -3.11 experiments/run_m5_benchmarks.py --board-sizes 5 --trials 1 --population-size 10 --generations 3
```

The smoke test was executed successfully to verify that the benchmark pipeline could run and export results.

### Full Benchmark Configuration

The standardized benchmark configuration was:

- Board sizes: 5, 6, and 8.
- Trials per algorithm and board size: 20.
- GA population size: 100.
- GA generations: 500.
- Starting position: (0, 0).
- Algorithms: Plain Backtracking, Warnsdorff Backtracking, GA, and MA.

Plain Backtracking was evaluated only on board sizes 5 and 6, while Warnsdorff Backtracking, GA, and MA were evaluated on all three board sizes.

### Full Benchmark Command

```bash
py -3.11 experiments/run_m5_benchmarks.py
```

The full benchmark generated **220 experiment records**, distributed as follows:

- Plain Backtracking: 40 records.
- Warnsdorff Backtracking: 60 records.
- Genetic Algorithm (GA): 60 records.
- Memetic Algorithm (MA): 60 records.

The results were exported to:

`experiments/results/m5_algorithm_benchmark.csv`

### Standard Analysis

The analysis script was executed successfully:

```bash
py -3.11 experiments/analyze_m5_results.py
```

It generated:

`experiments/results/m5_summary.csv`

The script also generated the following visualizations:

- `m5_success_rate.png`
- `m5_execution_time.png`
- `m5_mean_coverage.png`

### Extended Statistical Analysis

The extended analysis script was executed successfully:

```bash
py -3.11 experiments/m5_extended_analysis.py
```

It generated:

- `m5_extended_summary.csv`
- `m5_runtime_boxplot.png`
- `m5_success_wilson_intervals.png`

The extended summary includes descriptive statistics such as mean, median, standard deviation, minimum and maximum execution time, mean iterations or generations, mean coverage, and 95% Wilson confidence intervals for success rates.

## 5. Notebook Validation

The following notebooks were executed successfully:

1. `01_Experiment_Design.ipynb`
2. `02_Data_Collection.ipynb`
3. `03_Data_Analysis.ipynb`

The notebooks generated summary data and visualization files, including execution time, success rate, and board coverage charts.

## 6. Generated Artifacts

The following outputs were verified or generated in `experiments/results/`:

### Benchmark and Summary Data

- `m1_backtracking_raw.csv`
- `m5_algorithm_benchmark.csv`
- `m5_summary.csv`
- `m5_extended_summary.csv`
- `m5_notebook_summary.csv`

### Standard Analysis Charts

- `m5_execution_time.png`
- `m5_success_rate.png`
- `m5_mean_coverage.png`

### Extended Analysis Charts

- `m5_runtime_boxplot.png`
- `m5_success_wilson_intervals.png`

### Notebook Charts

- `notebook_execution_time.png`
- `notebook_success_rate.png`
- `notebook_coverage.png`

## 7. Quality Notes

- The benchmark script checks that GA and MA implementations are available before running experiments.
- Placeholder implementations are not accepted as valid benchmark results.
- GA and MA iterations represent generations, not search-node counts.
- Backtracking iterations represent node expansions according to the current implementation.
- The standardized benchmark uses 20 trials per algorithm and board size.
- Plain Backtracking is evaluated only on board sizes 5 and 6 in the standardized benchmark.
- The extended analysis calculates 95% Wilson confidence intervals for success rates.

## 8. Conclusion

M5 testing and benchmarking tasks were executed successfully.

All 84 automated tests passed, along with 18 subtests. The standardized benchmark generated 220 experiment records using a consistent configuration of 20 trials, a population size of 100, and 500 generations for the evolutionary algorithms.

The standard and extended analysis scripts executed successfully and generated their corresponding summary CSV files and visualizations. All three notebooks were also executed successfully.

These results provide experimental data, statistical summaries, and visual evidence for evaluating the performance of the implemented algorithms.