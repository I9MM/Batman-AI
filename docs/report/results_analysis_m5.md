# M5 Results Analysis

## 1. Overview

This report presents the experimental results of four algorithm variants for solving the Knight's Tour problem:

- Backtracking, Plain variant
- Backtracking, Warnsdorff variant
- Genetic Algorithm (GA)
- Memetic Algorithm (MA)

The benchmark was conducted using board sizes 5, 6, and 8, with 20 trials per algorithm and board size.

The evolutionary algorithms used the following configuration:

- Population size: 100
- Maximum generations: 500
- Starting position: (0, 0)

Plain Backtracking was evaluated on board sizes 5 and 6, while Warnsdorff Backtracking, GA, and MA were evaluated on all three board sizes.

A total of **220 benchmark records** were collected. The results presented below are generated from `experiments/results/m5_summary.csv`.

## 2. Evaluation Metrics

The following metrics were used:

- **Success Rate:** Percentage of trials that found a complete valid tour.
- **Mean Execution Time:** Average time required to execute the algorithm.
- **Standard Deviation:** Sample standard deviation of execution time.
- **Mean Iterations:** Average number of iterations or generations.
- **Mean Coverage:** Average percentage of board squares visited.

For GA and MA, iterations represent generations, not search nodes. For Backtracking, the iterations field represents node expansions according to the current implementation.

## 3. Experimental Results

| Algorithm | Board Size | Trials | Success Rate | Mean Time (s) | Std. Dev. (s) | Mean Iterations | Mean Coverage |
|---|---:|---:|---:|---:|---:|---:|---:|
| Backtracking Plain | 5 | 20 | 100% | 0.019387 | 0.005438 | 5010.00 | 100% |
| Backtracking Plain | 6 | 20 | 100% | 0.310723 | 0.066327 | 183635.00 | 100% |
| Backtracking Warnsdorff | 5 | 20 | 100% | 0.000466 | 0.000175 | 25.00 | 100% |
| Backtracking Warnsdorff | 6 | 20 | 100% | 0.000583 | 0.000230 | 36.00 | 100% |
| Backtracking Warnsdorff | 8 | 20 | 100% | 0.000533 | 0.000188 | 64.00 | 100% |
| GA | 5 | 20 | 0% | 1.204602 | 0.269610 | 500.00 | 68.60% |
| GA | 6 | 20 | 0% | 1.136693 | 0.266319 | 500.00 | 68.06% |
| GA | 8 | 20 | 0% | 1.589246 | 0.194611 | 500.00 | 66.80% |
| MA | 5 | 20 | 100% | 0.005018 | 0.001963 | 1.00 | 100% |
| MA | 6 | 20 | 100% | 0.025564 | 0.008558 | 1.85 | 100% |
| MA | 8 | 20 | 100% | 0.076857 | 0.027621 | 2.90 | 100% |

## 4. Results Analysis

### 4.1 Backtracking

Both Backtracking variants achieved a 100% success rate on all board sizes they were tested on.

The Warnsdorff heuristic significantly reduced the search effort and execution time compared with Plain Backtracking.

For example, on the 6x6 board, Plain Backtracking required an average of 183,635 node expansions and approximately 0.311 seconds, while Warnsdorff required only 36 iterations and approximately 0.000583 seconds.

Warnsdorff also solved the 8x8 board successfully in all 20 trials, with an average execution time of approximately 0.000533 seconds.

These results demonstrate the effectiveness of heuristic move ordering in reducing the search effort for the tested board sizes.

### 4.2 Genetic Algorithm (GA)

GA achieved a 0% success rate across all tested board sizes within the 500-generation limit.

It maintained partial board coverage, with average coverage ranging from approximately 66.80% to 68.60%.

The average execution time ranged from approximately 1.14 to 1.59 seconds per trial.

These results indicate that the current GA configuration did not converge to a complete valid Knight's Tour in the tested experiments. Although it generated relatively long partial tours, it was unable to satisfy all the requirements of a complete solution.

Further investigation and parameter tuning may be needed to improve its performance.

### 4.3 Memetic Algorithm (MA)

MA achieved a 100% success rate across all tested board sizes: 5, 6, and 8.

Its average number of generations increased with board size:

- 5x5: 1.00 generation.
- 6x6: 1.85 generations.
- 8x8: 2.90 generations.

Its mean execution time also increased with board size, from approximately 0.005 seconds on the 5x5 board to 0.077 seconds on the 8x8 board.

The standard deviation of execution time increased as the board size increased, indicating greater variation in runtime across trials.

These results show that the local search component helped MA achieve complete valid tours consistently in the tested experiments. MA also outperformed GA in terms of success rate and solution quality under the selected configuration.

## 5. Overall Comparison

The experimental results show clear differences between the four tested algorithm variants.

- **Backtracking with Warnsdorff:** Achieved a 100% success rate across all tested board sizes, with extremely low execution times and a small number of node expansions.
- **Plain Backtracking:** Successfully solved all trials on board sizes 5 and 6, but required substantially more search effort than Warnsdorff.
- **Genetic Algorithm (GA):** Did not find a complete valid tour in any of the 60 trials. It produced partial tours with average coverage above 66%.
- **Memetic Algorithm (MA):** Achieved a 100% success rate across all 60 trials on board sizes 5, 6, and 8, using relatively few generations.

It is important to distinguish between board coverage and algorithm success. A high coverage percentage does not necessarily mean that a valid Knight's Tour was found. A successful solution must visit every square exactly once while following the legal knight movement rules.

## 6. Conclusion

Based on the collected experimental results, Backtracking with the Warnsdorff heuristic was the fastest and most efficient approach among the tested algorithms. It achieved complete solutions across all tested board sizes while maintaining extremely low execution times.

The Memetic Algorithm also demonstrated strong performance, achieving a 100% success rate across all tested board sizes. Its local search component contributed to finding complete tours in a small number of generations.

The Genetic Algorithm did not find complete solutions within the configured limit of 500 generations, although it maintained partial board coverage.

Plain Backtracking successfully solved the 5x5 and 6x6 boards, but required significantly more search effort than the Warnsdorff variant.

Overall, the results highlight the effectiveness of heuristic guidance in Backtracking and the contribution of local search to evolutionary algorithms. They also demonstrate the importance of evaluating both solution quality and computational cost when comparing different approaches to the Knight's Tour problem.