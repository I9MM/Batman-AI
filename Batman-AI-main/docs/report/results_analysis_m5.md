# M5 Results Analysis

## 1. Overview

This report presents the experimental results of the three required algorithms for solving the Knight's Tour problem (Backtracking with two variants, plain DFS and Warnsdorff-ordered, the Genetic Algorithm and the Memetic Algorithm):

- Backtracking, Plain variant
- Backtracking, Warnsdorff variant
- Genetic Algorithm (GA)
- Memetic Algorithm (MA)

The benchmark was conducted using board sizes 5, 6, 8, 10, 12, and 16, with 3 trials per algorithm and board size.

A population size of 50 and a maximum of 200 generations were used for GA and MA.

A total of 60 benchmark records were collected. The table below is generated from `experiments/results/m5_summary.csv` (the same run used in the final report).

## 2. Evaluation Metrics

The following metrics were used:

- **Success Rate:** Percentage of trials that found a complete valid tour.
- **Mean Execution Time:** Average time required to execute the algorithm.
- **Standard Deviation:** Population standard deviation of execution time.
- **Mean Iterations:** Average number of iterations or generations.
- **Mean Coverage:** Average percentage of board squares visited.

For GA and MA, iterations represent generations, not search nodes. For Backtracking, the iterations field represents node expansions according to the current implementation.

## 3. Experimental Results

| Algorithm | Board Size | Success Rate | Mean Time (s) | Std. Dev. (s) | Mean Iterations | Mean Coverage |
|---|---:|---:|---:|---:|---:|---:|
| Backtracking Plain | 5 | 100% | 0.0178 | 0.0036 | 5009 | 100% |
| Backtracking Plain | 6 | 100% | 0.7859 | 0.0577 | 183634 | 100% |
| Backtracking Warnsdorff | 5 | 100% | 0.0004 | 0.0001 | 24 | 100% |
| Backtracking Warnsdorff | 6 | 100% | 0.0005 | 0.0002 | 35 | 100% |
| Backtracking Warnsdorff | 8 | 100% | 0.0016 | 0.0005 | 63 | 100% |
| Backtracking Warnsdorff | 10 | 100% | 0.0008 | 0.0001 | 99 | 100% |
| Backtracking Warnsdorff | 12 | 100% | 0.0017 | 0.0004 | 143 | 100% |
| Backtracking Warnsdorff | 16 | 100% | 0.0027 | 0.0005 | 255 | 100% |
| GA | 5 | 0% | 0.4072 | 0.0441 | 200 | 69.33% |
| GA | 6 | 0% | 0.5276 | 0.0013 | 200 | 66.67% |
| GA | 8 | 0% | 0.5929 | 0.1522 | 200 | 61.98% |
| GA | 10 | 0% | 0.7202 | 0.0785 | 200 | 62.33% |
| GA | 12 | 0% | 0.7137 | 0.0429 | 200 | 60.65% |
| GA | 16 | 0% | 1.3757 | 0.1176 | 200 | 59.77% |
| MA | 5 | 100% | 0.0173 | 0.0024 | 2.00 | 100% |
| MA | 6 | 100% | 0.0342 | 0.0097 | 2.67 | 100% |
| MA | 8 | 100% | 0.0389 | 0.0133 | 5.00 | 100% |
| MA | 10 | 66.67% | 0.7489 | 0.9560 | 70.33 | 99.67% |
| MA | 12 | 66.67% | 1.1357 | 1.4612 | 71.00 | 99.07% |
| MA | 16 | 0% | 4.8466 | 0.8140 | 200 | 93.10% |

## 4. Results Analysis

### 4.1 Backtracking

Backtracking with the Warnsdorff heuristic achieved a 100% success rate across all tested board sizes.

It also showed very low execution times, remaining below 0.004 seconds in all tested cases.

Plain Backtracking achieved a 100% success rate on board sizes 5 and 6, but its execution time and number of explored nodes increased significantly on the larger tested board.

This demonstrates the effectiveness of the Warnsdorff heuristic in reducing the search effort.

### 4.2 Genetic Algorithm (GA)

GA achieved a 0% success rate across all tested board sizes within the 200-generation limit.

Although it reached partial board coverage, its average coverage decreased as the board size increased, reaching approximately 59.77% on the 16x16 board.

This indicates that the current GA configuration did not consistently converge to a complete valid tour within the available generations.

The results suggest that the GA implementation and its parameters require further investigation and tuning.

### 4.3 Memetic Algorithm (MA)

MA achieved a 100% success rate on board sizes 5, 6, and 8.

For board