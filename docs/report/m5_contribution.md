# M5 Contribution: Experiments & Quality Assurance

## Role
M5 is responsible for experiment design, benchmark execution, data collection, performance analysis, visualizations, and quality assurance across the integrated project.

## Experimental methodology
The benchmark dataset currently included in experiments/results/m5_algorithm_benchmark.csv contains 220 runs: 20 repetitions for each algorithm/board-size configuration represented in the file (3 configurations × 20 runs for Warnsdorff, GA, and MA, plus 2 configurations × 20 runs for Plain Backtracking). The tested board sizes are 5, 6, and 8. The start square recorded in the dataset is (0,0). The algorithms represented are Backtracking (Plain), Backtracking (Warnsdorff), Genetic Algorithm (GA), and Memetic Algorithm (MA). Plain Backtracking is included only for n≤6. The GA/MA configuration documented in the results report is population size 100 and a maximum of 500 generations.

The collected metrics include success, independent complete-tour validity, execution time, iterations, node expansions for backtracking, generations for evolutionary methods, fitness, visited squares, and coverage percentage. Each stochastic run is associated with a recorded seed and run ID.

## Quality assurance
The M5 test suite checks board move generation, tour validation, result-metric consistency, GA chromosome operators, MA partial-path validity, benchmark-row contracts, and generated notebook/artifact structure. The integrated repository test command was executed in the supplied environment:

`python -m pytest -q`

**Observed result:** 86 tests passed and 18 subtests passed. This statement refers to the test run performed while preparing this M5 package; it is not a guarantee about a different machine or later code revision.

The benchmark runner independently validates returned partial paths for bounds, unique squares, correct start position, and legal consecutive knight moves. A solver that reports success with an invalid complete tour causes the benchmark to stop with an assertion error.

## Findings from the supplied benchmark data

- Warnsdorff Backtracking achieved complete tours in all recorded runs across the tested sizes.
- Plain Backtracking achieved complete tours in its recorded n=5 and n=6 runs, with a much larger search effort at n=6 than Warnsdorff ordering.
- GA did not produce a complete tour in the recorded runs under the tested configuration; it produced partial paths, so the result should be reported as a limitation of this implementation/configuration, not as proof that GAs cannot solve Knight's Tour.
- MA achieved complete tours in all recorded runs for n=5, 6, and 8.

## Interpretation and limitations
The current CSV uses 20 trials per configuration on board sizes 5, 6, and 8 from a single start square (0,0). While it expands sample size to 20 runs per configuration, it still uses one start square and a subset of board sizes. Report means and standard deviations descriptively, and avoid claiming statistical significance. A broader final experiment can expand across additional board sizes and at least three valid start squares, as specified in the project plan. Keep the exact seed, start square, parameters, and software version with every run. Do not merge datasets from different configurations without preserving those fields.

The existing CSV does not contain per-generation fitness histories. Consequently, a true convergence curve cannot be reconstructed from that file. A supplementary run was performed for GA and MA on n=5, 6, and 8, with 3 repetitions, population 50, and up to 200 generations. The per-generation histories are saved separately as `experiments/results/m5_convergence_history.csv`, with plots `m5_convergence_n5.png`, `m5_convergence_n6.png`, and `m5_convergence_n8.png`. These 18 new runs must be clearly distinguished from the existing 60-run dataset.
