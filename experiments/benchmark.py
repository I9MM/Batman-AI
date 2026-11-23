"""Benchmark and empirical evaluation suite for Knight's Tour solvers.

Owned by Member 5 (Experiments & QA Lead).
Runs structured benchmarks across Backtracking (Plain & Warnsdorff), GA, and MA,
recording timing, node expansions, and success rates to CSV and visualization figures.
"""

import os
import sys
import csv
import time
from typing import List, Dict, Any

# Ensure parent directory is on sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import src.backtracking as backtracking
import src.ga as ga
import src.ma as ma
from src.board import is_valid_tour


def run_benchmark(
    board_sizes: List[int] = [5, 6, 8, 10, 12, 16],
    trials: int = 3,
    output_dir: str = "experiments/results",
) -> List[Dict[str, Any]]:
    """Execute comparative benchmark suite across algorithms and board sizes."""
    os.makedirs(output_dir, exist_ok=True)
    records: List[Dict[str, Any]] = []

    print("=" * 65)
    print(f"{'Algorithm':<28} | {'n':<4} | {'Success':<8} | {'Time (s)':<10} | {'Nodes':<8}")
    print("=" * 65)

    for n in board_sizes:
        # 1. Backtracking with Warnsdorff heuristic
        for trial in range(trials):
            res = backtracking.solve(n=n, start=(0, 0), mode="warnsdorff", timeout=10.0)
            valid = is_valid_tour(res.path, n) if res.success else False
            rec = {
                "algorithm": "Backtracking (Warnsdorff)",
                "n": n,
                "trial": trial + 1,
                "success": res.success and valid,
                "time_taken": res.time_taken,
                "iterations": res.iterations,
                "visited": res.visited_count,
                "coverage": res.coverage_percentage,
            }
            records.append(rec)
            print(f"{rec['algorithm']:<28} | {n:<4} | {str(rec['success']):<8} | {rec['time_taken']:<10.5f} | {rec['iterations']:<8}")

        # 2. Plain Backtracking (only up to n=6 due to exponential runtime)
        if n <= 6:
            for trial in range(trials):
                res = backtracking.solve(n=n, start=(0, 0), mode="plain", timeout=5.0)
                valid = is_valid_tour(res.path, n) if res.success else False
                rec = {
                    "algorithm": "Backtracking (Plain)",
                    "n": n,
                    "trial": trial + 1,
                    "success": res.success and valid,
                    "time_taken": res.time_taken,
                    "iterations": res.iterations,
                    "visited": res.visited_count,
                    "coverage": res.coverage_percentage,
                }
                records.append(rec)
                print(f"{rec['algorithm']:<28} | {n:<4} | {str(rec['success']):<8} | {rec['time_taken']:<10.5f} | {rec['iterations']:<8}")

        # 3. Genetic Algorithm (GA) - on smaller sizes
        if n <= 8:
            res_ga = ga.solve(n=n, start=(0, 0), generations=300, population_size=80)
            rec_ga = {
                "algorithm": "Genetic Algorithm (GA)",
                "n": n,
                "trial": 1,
                "success": res_ga.success,
                "time_taken": res_ga.time_taken,
                "iterations": res_ga.iterations,
                "visited": res_ga.visited_count,
                "coverage": res_ga.coverage_percentage,
            }
            records.append(rec_ga)
            print(f"{rec_ga['algorithm']:<28} | {n:<4} | {str(rec_ga['success']):<8} | {rec_ga['time_taken']:<10.5f} | {rec_ga['iterations']:<8}")

        # 4. Memetic Algorithm (MA) - on smaller sizes
        if n <= 8:
            res_ma = ma.solve(n=n, start=(0, 0), generations=200, population_size=60)
            rec_ma = {
                "algorithm": "Memetic Algorithm (MA)",
                "n": n,
                "trial": 1,
                "success": res_ma.success,
                "time_taken": res_ma.time_taken,
                "iterations": res_ma.iterations,
                "visited": res_ma.visited_count,
                "coverage": res_ma.coverage_percentage,
            }
            records.append(rec_ma)
            print(f"{rec_ma['algorithm']:<28} | {n:<4} | {str(rec_ma['success']):<8} | {rec_ma['time_taken']:<10.5f} | {rec_ma['iterations']:<8}")

    print("=" * 65)

    # Save to CSV
    csv_path = os.path.join(output_dir, "benchmark_results.csv")
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["algorithm", "n", "trial", "success", "time_taken", "iterations", "visited", "coverage"])
        writer.writeheader()
        writer.writerows(records)

    print(f"Results saved to {csv_path}")

    # Generate plot if matplotlib is available
    try:
        import matplotlib.pyplot as plt

        # Aggregate average time per algorithm per board size
        data_by_algo: Dict[str, Dict[int, List[float]]] = {}
        for r in records:
            algo = r["algorithm"]
            data_by_algo.setdefault(algo, {}).setdefault(r["n"], []).append(r["time_taken"])

        fig, ax = plt.subplots(figsize=(9, 5))
        for algo, sizes_dict in data_by_algo.items():
            sizes = sorted(sizes_dict.keys())
            avg_times = [sum(sizes_dict[s]) / len(sizes_dict[s]) for s in sizes]
            ax.plot(sizes, avg_times, marker="o", label=algo)

        ax.set_title("Knight's Tour: Execution Time vs Board Size (n x n)")
        ax.set_xlabel("Board Dimension (n)")
        ax.set_ylabel("Average Execution Time (seconds)")
        ax.set_yscale("log")
        ax.grid(True, linestyle="--", alpha=0.6)
        ax.legend()
        plt.tight_layout()

        plot_path = os.path.join(output_dir, "benchmark_comparison.png")
        plt.savefig(plot_path, dpi=300)
        plt.close()
        print(f"Benchmark chart saved to {plot_path}")
    except Exception as e:
        print(f"Plot generation skipped: {e}")

    return records


if __name__ == "__main__":
    run_benchmark()
