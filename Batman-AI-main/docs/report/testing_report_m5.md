# M5 Testing Report

## 1. Scope

M5 quality checks cover:

- Board utilities and tour validation.
- Backtracking algorithm testing.
- GA and MA integration contracts.
- Benchmark data validation.
- Notebook structure and execution.
- Generated experiment results and analysis files.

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

**40 tests passed, with 18 subtests passed.**

No test failures were reported.

These results confirm that the tested project components and integration contracts passed the automated quality checks.

## 4. Benchmark Testing

### Smoke Test Command

```bash
py -3.11 experiments/run_m5_benchmarks.py --board-sizes 5 --trials 1 --population-size 10 --generations 3
```

The smoke test was executed successfully to verify that the benchmark pipeline could run and export results.

### Full Benchmark Command

```bash
py -3.11 experiments/run_m5_benchmarks.py --board-sizes 5 6 8 10 12 16 --trials 3 --population-size 50 --generations 200
```

The full benchmark generated **60 experiment records** covering the three algorithms (Backtracking in its plain and Warnsdorff variants, GA and MA) and the tested board sizes.

The results were exported to:

`experiments/results/m5_algorithm_benchmark.csv`

The analysis script was also executed successfully:

```bash
py -3.11 experiments/analyze_m5_results.py
```

It generated:

`experiments/results/m5_summary.csv`

## 5. Notebook Validation

The following notebooks were executed successfully:

1. `01_Experiment_Design.ipynb`
2. `02_Data_Collection.ipynb`
3. `03_Data_Analysis.ipynb`

The notebooks generated summary data and visualization files, including execution time, success rate, and board coverage charts.

## 6. Generated Artifacts

The following outputs were verified in `experiments/results/`:

- `m1_backtracking_raw.csv`
- `m5_algorithm_benchmark.csv`
- `m5_summary.csv`
- `m5_notebook_summary.csv`
- `m5_execution_time.png`
- `m5_success_rate.png`
- `m5_mean_coverage.png`
- `notebook_execution_time.png`
- `notebook_success_rate.png`
- `notebook_coverage.png`

## 7. Quality Notes

- The benchmark script checks that GA and MA implementations are available before running experiments.
- Placeholder implementations are not accepted as valid benchmark results.
- GA and MA iterations represent generations, not search-node counts.
- Backtracking iterations represent node expansions according to the current implementation.
- Benchmark results are based on three trials per algorithm and board size.

## 8. Conclusion

M5 testing and benchmarking tasks were executed successfully.

All 40 automated tests passed, along with 18 subtests. The full benchmark generated 60 records, the analysis script produced the summary CSV, and all three notebooks executed successfully.

The generated reports, CSV files, and visualizations provide the experimental evidence needed for the project's performance evaluation.