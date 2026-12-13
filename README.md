# Batman AI - Knight's Tour Solver

AI course project (AI310 / CS361) for solving and visualizing the **Knight's Tour** problem on an `n x n` chessboard using three different approaches: Backtracking, a Genetic Algorithm, and a Memetic Algorithm.

You can run everything from the terminal or through the desktop GUI (built with CustomTkinter and Matplotlib).

## What's Implemented

1. **Backtracking (`src/backtracking.py`)**
   - Plain DFS (mostly here as a baseline—gets slow fast past 6x6).
   - Warnsdorff's heuristic with three tie-breaking options: `distance_from_center` (default), `secondary_degree`, or `none`.
   - Supports both open and closed tours, plus an iterative stack-based option (`--iterative`) so larger boards don't hit Python's recursion limit.

2. **Genetic Algorithm (`src/ga.py`)**
   - Each chromosome is a list of `n^2 - 1` move indices (`0..7`), decoded step by step from the start square.
   - Uses two-point crossover by default (`one_point` is also supported), `tournament` or `top_pool` selection, single-gene mutation, and elitism.

3. **Memetic Algorithm (`src/ma.py`, `src/local_search.py`)**
   - Built on top of the same GA encoding so we can directly compare the effect of local search.
   - Applies local improvement to each child using either Warnsdorff-guided `repair` (default), `hill_climbing`, or `both`, with `lamarckian` or `baldwinian` learning.
   - Also supports `roulette` selection so we could reproduce the Al-Gharaibeh et al. (2007) baseline settings.

4. **GUI (`src/gui/`)**
   - Pick board size (up to 20x20 in the GUI), click any square to set the start position, tweak solver parameters, and animate the tour with Play/Pause, Step, Reset, and a speed slider.
   - Includes a live **Convergence Plot** tab for GA/MA and a **Compare All** tab to run Backtracking, GA, and MA side by side.

## Feasibility Rules

Before starting any search, `src/board.py` filters out impossible setups:
- `n = 1`: trivial open tour only (no closed tour).
- `n = 2, 3, 4`: no knight's tour exists.
- Odd `n`: closed tours are impossible. For odd `n >= 5`, an open tour only exists if the start square has `(row + col) % 2 == 0`.
- Even `n >= 6`: open and closed tours exist from any starting square.

## Setup

Needs Python 3.10+.

```bash
git clone https://github.com/I9MM/Batman-AI.git
cd Batman-AI
pip install -r requirements.txt
pip install -r requirements-m5.txt
```

## Running the Project

Launch the GUI:
```bash
python main.py --gui
```

Run from the CLI:
```bash
# Warnsdorff backtracking on 8x8 from (0, 0)
python main.py -n 8 --algo warnsdorff

# Closed tour on 10x10 starting from (3, 4)
python main.py -n 10 --start 3,4 --algo warnsdorff --closed

# Larger board using iterative DFS
python main.py -n 16 --algo warnsdorff --iterative

# Genetic / Memetic Algorithm
python main.py -n 8 --algo ga
python main.py -n 8 --algo ma
```

Run tests and benchmarks:
```bash
python main.py --test
python main.py --benchmark
```

## Quick Benchmark Overview

Sample open-tour results starting from `(0, 0)` (exact times depend on the machine; report benchmark settings use `pop=50`, `gen=200`, 3 seeded trials for GA/MA, and `n = 20` from solver tests, while solver/GUI defaults are `pop=100`, `gen=500`, `crossover_rate=0.8`, `mutation_rate=0.05`, `tournament_size=5`, `elitism_count=2`, `local_search_budget=20`; full CSVs and parameter studies are in `experiments/results/`):

| Algorithm | Board | Success | Avg. Time | Nodes / Generations |
| :--- | :---: | :---: | :---: | :---: |
| Warnsdorff Backtracking | 5x5 | 100% | ~0.0004 s | 25 nodes |
| Plain Backtracking | 5x5 | 100% | ~0.018 s | 5,010 nodes |
| Warnsdorff Backtracking | 6x6 | 100% | ~0.0005 s | 36 nodes |
| Plain Backtracking | 6x6 | 100% | ~0.79 s | 183,635 nodes |
| Warnsdorff Backtracking | 8x8 | 100% | ~0.0016 s | 64 nodes |
| Genetic Algorithm (GA) | 8x8 | 0% | ~0.59 s | 200 gen (~62% coverage) |
| Memetic Algorithm (MA) | 8x8 | 100% | ~0.039 s | 4–6 gen (avg 5) |
| Warnsdorff Backtracking | 16x16 | 100% | ~0.0027 s | 256 nodes |
| Warnsdorff Backtracking | 20x20 | 100% | ~0.004 s | 400 nodes |

In short: Warnsdorff backtracking solves every feasible board we tested in milliseconds without backtracking, pure GA plateaus on partial paths because random crossover breaks valid move prefixes, and adding Lamarckian Warnsdorff repair (MA) solves up to 8x8 consistently (and up to 12x12 reliably with a larger repair budget).

## Repo Layout

```text
Batman-AI/
├── main.py               # CLI entry point (--gui, --test, --benchmark)
├── requirements.txt      # Core runtime & GUI dependencies
├── requirements-m5.txt   # Test & notebook dependencies
├── src/
│   ├── board.py          # Move definitions, feasibility checks, tour validation
│   ├── result.py         # Shared Result dataclass
│   ├── backtracking.py   # Plain & Warnsdorff backtracking
│   ├── ga.py             # Genetic Algorithm
│   ├── local_search.py   # Warnsdorff repair & hill climbing
│   ├── ma.py             # Memetic Algorithm
│   └── gui/              # CustomTkinter app, board canvas, plots, compare tab, validator
├── experiments/          # Benchmark, convergence, and parameter-study scripts + results/
├── notebooks/            # Experiment design, data collection, and analysis notebooks
├── tests/                # pytest & unittest test suite (8 modules)
└── docs/                 # Literature reviews, UML/flowcharts, and final report
```

## Team

| Member | Role | Main Work |
| :--- | :--- | :--- |
| Member 1 | Team Leader & Backtracking | `board.py`, `result.py`, `backtracking.py`, `main.py`, repo integration |
| Member 2 | GA Lead | `ga.py`, GA operators & unit tests |
| Member 3 | MA Lead | `local_search.py`, `ma.py`, MA design & baseline comparison |
| Member 4 | GUI & Visualization | `src/gui/` (window, canvas animation, plots, Compare All, validator) |
| Member 5 | Experiments & QA | `experiments/`, `notebooks/`, `tests/`, QA & result analysis |
| Member 6 | Docs & Research | Literature review assembly, UML/flowcharts, final report, README |