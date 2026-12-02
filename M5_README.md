# M5 Deliverables — Experiments, Benchmarking, QA

This package contains only M5-owned additions. It does not replace `src/` or modify other members' algorithm implementations.

## Repository placement
- `experiments/run_m5_benchmarks.py` → repository `experiments/`
- `experiments/analyze_m5_results.py` → repository `experiments/`
- `experiments/results/m1_backtracking_raw.csv` → repository `experiments/results/`
- `notebooks/*.ipynb` → repository `notebooks/`
- `tests/test_m5_quality.py`, `tests/test_m5_artifacts.py` → repository `tests/`
- `docs/report/*.md` → repository `docs/report/`
- `requirements-m5.txt`, `M5_README.md` → repository root

Copy files into matching folders; do not overwrite team files. Add `requirements-m5.txt` packages to the existing `requirements.txt` rather than replacing it.

## Setup
`python -m pip install -r requirements-m5.txt`

## QA
`python -m pytest -q`

## Benchmark
Run only after checking out/integrating the team branch that contains implemented GA and MA:
`python experiments/run_m5_benchmarks.py --board-sizes 5 6 8 --trials 20`

## Analysis
`python experiments/analyze_m5_results.py`

## Data integrity
The original M1 CSV is retained as `m1_backtracking_raw.csv`. Its `visited` field means path squares visited; it is not a node-expansion metric. GA/MA output is not fabricated or assumed. Full results are produced by executing the benchmark on the integrated source.
