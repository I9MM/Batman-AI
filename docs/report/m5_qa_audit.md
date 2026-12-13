# M5 QA Audit and Remaining Limitations

## Verified in the supplied project snapshot
- `python -m pytest -q`: 102 passed, 18 subtests passed.
- The benchmark CSV contains 220 records.
- Each algorithm/board-size group in the CSV contains 20 records.
- The dataset uses start square (0,0); board sizes are 5, 6, and 8.
- Existing plots include execution time, success rate, and mean coverage.
- The current raw benchmark CSV does not include per-generation fitness history.

## QA cautions
1. The project plan calls for 20–30 runs per stochastic configuration and 3+ start squares. The current benchmark CSV provides 20 trials per configuration from a single start square `(0,0)` on board sizes `5`, `6`, and `8`, so expand across multiple start squares and broader board sizes for a fuller study.
2. The current benchmark CSV and summary match the experiment protocol defaults (20 trials, population 100, 500 generations, board sizes 5/6/8). Ensure the final report and narrative tables are reconciled to this actual run configuration rather than older pilot settings.
3. Convergence plots cannot be truthfully generated from the existing aggregate CSV. The separate convergence runner was executed and its new raw histories and plots are included in this package.
4. Do not describe the 20-trial single-start sample as statistically conclusive. The supplementary summary reports descriptive statistics and Wilson intervals for success proportions without formal hypothesis testing.
5. The benchmark's GA/MA `iterations` field is generations, while Backtracking's `iterations` field is the solver's search-iteration/node-expansion count. Do not compare these as if they were the same unit.
6. GUI responsiveness, cancellation behavior, and clean-machine installation require manual integration checks on the final merged application; the unit tests alone do not prove these GUI behaviors.

## Final run checklist
- [ ] Freeze the exact integrated commit/version.
- [ ] Run `python -m pytest -q` and save the terminal output.
- [ ] Run the benchmark for the agreed board sizes, 3+ starts, and 20–30 seeds per stochastic setting if time permits.
- [ ] Keep a separate raw CSV for every run batch, then aggregate while retaining seed and start-square columns.
- [ ] Run `python experiments/analyze_m5_results.py --input <final_raw_csv>`.
- [ ] Run `python experiments/run_m5_convergence.py` and archive its raw history CSV.
- [ ] Verify every success is a complete valid tour and reconcile report tables with the final CSV.
- [ ] Test the GUI on a clean machine and record screenshots / defects.