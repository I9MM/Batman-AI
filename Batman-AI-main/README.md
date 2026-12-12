# Knight's Tour Problem Solver (Batman AI)

An interactive, high-performance Python application designed to solve and visualize the **Knight's Tour Problem** on arbitrary $n \times n$ chessboards. The system implements and empirically evaluates three core artificial intelligence approaches:
1. **Backtracking Search** (Plain DFS and Heuristic-guided DFS via **Warnsdorff's Algorithm** with distance-from-center tie-breaking).
2. **Genetic Algorithm (GA)** (Evolutionary permutation/move-sequence search with tournament selection, single-point crossover, and elitism).
3. **Memetic Algorithm (MA)** (Hybrid evolutionary optimization combining GA exploration with Warnsdorff-guided local repair).

---

## 1. Mathematical Background & Existence Conditions

The Knight's Tour is equivalent to finding a Hamiltonian path (or Hamiltonian cycle for closed tours) on the knight's move graph:
- **$n = 1$:** Trivial open and closed tour of length 1.
- **$n \in \{2, 3, 4\}$:** Mathematically proven to have **no** knight's tour (Euler; Schwenk 1991).
- **Odd $n$ (Closed Tours):** A closed tour requires a bipartite graph to have an even number of vertices. Since $n^2$ is odd, no closed tour exists on any odd $n \times n$ chessboard.
- **$n = 5$ (Open Tours):** An open tour exists if and only if the starting square shares the color parity of the board corners ($(r + c) \pmod 2 = 0$).
- **Even $n \ge 6$:** Both open and closed tours exist for all starting squares (Schwenk's Theorem).

The system validates all inputs against these mathematical invariants before initiating any search.

---

## 2. Team Structure & Module Ownership

| Member | Role | Ownership & Deliverables |
| :--- | :--- | :--- |
| **Member 1** | **Team Leader & Backtracking Lead** | Core board utilities (`board.py`), Result container (`result.py`), Backtracking solver (`backtracking.py`), repo setup, integration. |
| **Member 2** | **GA Lead** | Chromosome encoding, fitness evaluation, evolutionary operators, GA engine (`ga.py`). |
| **Member 3** | **MA Lead** | Local search repair strategies (`local_search.py`), Memetic Algorithm engine (`ma.py`). |
| **Member 4** | **GUI & Visualisation Lead** | Interactive Tkinter visualizer, asynchronous worker threading, canvas animation (`gui/app.py`). |
| **Member 5** | **Experiments & QA Lead** | Unit test suite (`tests/`), benchmark script (`experiments/benchmark.py`), CSV/plot generation. |
| **Member 6** | **Documentation & Research Lead** | Literature review assembly, technical reports (`docs/`), UML/flowchart specifications. |

---

## 3. Project Structure

```text
Batman-AI/
├── .github/
│   └── pull_request_template.md  # Standardized PR template for collaboration
├── docs/
│   ├── literature_review_m1..m6.md # One paper review per team member
│   ├── report/                   # Final report (PDF/DOCX), design docs, QA and results
│   └── diagrams/                 # UML diagrams and flowcharts (PDF)
├── experiments/
│   ├── benchmark.py              # Automated empirical evaluation suite
│   └── results/                  # Generated CSVs and comparison figures
├── src/
│   ├── __init__.py
│   ├── board.py                  # Moves, board bounds, mathematical validation
│   ├── result.py                 # Common Result dataclass
│   ├── backtracking.py           # Warnsdorff and plain backtracking solvers
│   ├── ga.py                     # Genetic Algorithm implementation
│   ├── local_search.py           # Warnsdorff repair and local search operators
│   ├── ma.py                     # Memetic Algorithm implementation
│   └── gui/
│       ├── __init__.py
│       └── app.py                # Tkinter graphical interface
├── tests/
│   ├── test_board.py             # Validation and board logic unit tests
│   └── test_backtracking.py      # Backtracking and heuristic unit tests
├── .gitignore
├── main.py                       # Unified CLI and application runner
├── README.md
└── requirements.txt
```

---

## 4. Installation & Setup

Ensure Python 3.10+ is installed on your system.

```bash
# Clone the repository
git clone https://github.com/I9MM/Batman-AI.git
cd Batman-AI

# Install dependencies
pip install -r requirements.txt
```

---

## 5. Usage Guide

### Command-Line Interface (CLI)
Solve an $8 \times 8$ board starting from corner `(0, 0)` using Warnsdorff's heuristic:
```bash
python main.py -n 8 --algo warnsdorff
```

Specify a custom start square and tie-breaking strategy:
```bash
python main.py -n 10 --start 3,4 --algo warnsdorff --tie-breaker distance_from_center
```

Run stack-based iterative DFS (avoiding deep recursion limits on large boards):
```bash
python main.py -n 16 --algo warnsdorff --iterative
```

Run Genetic Algorithm or Memetic Algorithm:
```bash
python main.py -n 6 --algo ma
```

### Launch Interactive GUI
Run the visualizer to select board size, choose algorithms, and watch step-by-step path animations in real time:
```bash
python main.py --gui
```

### Run Unit Tests
Execute the automated test suite covering all validators, heuristics, and mathematical parity constraints:
```bash
python main.py --test
# Or directly via unittest:
python -m unittest discover -s tests -v
```

### Run Benchmark Experiments
Collect comparative performance metrics across board sizes and export CSV data and plots to `experiments/results/`:
```bash
python main.py --benchmark
```

---

## 6. Empirical Performance Summary

Sample benchmark results obtained across algorithms on standard hardware:

| Algorithm | Board Size ($n$) | Success | Avg. Execution Time | Nodes / Iterations |
| :--- | :--- | :--- | :--- | :--- |
| **Warnsdorff Backtracking** | $5 \times 5$ | **100%** | $0.00015\text{ s}$ | $24$ |
| **Plain Backtracking** | $5 \times 5$ | **100%** | $0.00800\text{ s}$ | $5,009$ |
| **Warnsdorff Backtracking** | $6 \times 6$ | **100%** | $0.00022\text{ s}$ | $35$ |
| **Plain Backtracking** | $6 \times 6$ | **100%** | $0.29000\text{ s}$ | $183,634$ |
| **Warnsdorff Backtracking** | $8 \times 8$ | **100%** | $0.00045\text{ s}$ | $63$ |
| **Memetic Algorithm (MA)** | $8 \times 8$ | **100%** | $0.01300\text{ s}$ | $3\text{ gen}$ |
| **Warnsdorff Backtracking** | $16 \times 16$ | **100%** | $0.00220\text{ s}$ | $255$ |
| **Warnsdorff Backtracking** | $20 \times 20$ | **100%** | $0.00390\text{ s}$ | $399$ |

Warnsdorff's algorithm with distance-from-center tie-breaking exhibits near-linear $O(n^2)$ time with zero backtracks on standard board sizes, avoiding the exponential $O(8^{n^2})$ state explosion observed in plain search.
