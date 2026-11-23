"""Benchmark evaluation script for Backtracking search on the Knight's Tour.

Owned by Member 1 (Task 9.3: Data Set 1 - Plain vs Warnsdorff).
Benchmarking of GA and MA to be integrated by Member 5.
"""

import os
import sys
import csv
from typing import List, Dict, Any

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import src.backtracking as backtracking
from src.board import is_valid_tour


def run_benchmark(
    board_sizes: List[int] = [5, 6, 8, 10, 12, 16],
    trials: int = 3,
    output_dir: str = "experiments/results",
) -> List[Dict[str, Any]]:
    os.makedirs(output_dir, exist_ok=True)
    records: List[Dict[str, Any]] = []

    print("=" * 65)
    print(f"{'Algorithm':<28} | {'n':<4} | {'Success':<8} | {'Time (s)':<10} | {'Nodes':<8}")
    print("=" * 65)

    for n in board_sizes:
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

    print("=" * 65)

    csv_path = os.path.join(output_dir, "benchmark_results.csv")
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["algorithm", "n", "trial", "success", "time_taken", "iterations", "visited", "coverage"])
        writer.writeheader()
        writer.writerows(records)

    try:
        import matplotlib.pyplot as plt

        data_by_algo: Dict[str, Dict[int, List[float]]] = {}
        for r in records:
            algo = r["algorithm"]
            data_by_algo.setdefault(algo, {}).setdefault(r["n"], []).append(r["time_taken"])

        fig, ax = plt.subplots(figsize=(8, 4.5))
        for algo, sizes_dict in data_by_algo.items():
            sizes = sorted(sizes_dict.keys())
            avg_times = [sum(sizes_dict[s]) / len(sizes_dict[s]) for s in sizes]
            ax.plot(sizes, avg_times, marker="o", label=algo)

        ax.set_title("Backtracking: Plain vs Warnsdorff Heuristic")
        ax.set_xlabel("Board Size (n)")
        ax.set_ylabel("Execution Time (s)")
        ax.set_yscale("log")
        ax.grid(True, linestyle="--", alpha=0.5)
        ax.legend()
        plt.tight_layout()

        plot_path = os.path.join(output_dir, "benchmark_comparison.png")
        plt.savefig(plot_path, dpi=300)
        plt.close()
    except Exception:
        pass

    return records


if __name__ == "__main__":
    run_benchmark()
