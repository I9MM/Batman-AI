"""Run reproducible M5 benchmarks for Backtracking, GA, and MA."""
from __future__ import annotations

import argparse
import csv
import random
import sys
import time
from pathlib import Path
from typing import Callable

ROOT = Path(__file__).resolve().parents[1]
PROJECT_ROOT = ROOT
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.backtracking import solve as solve_backtracking
from src.board import check_tour_feasibility, is_valid_tour, is_valid_position, is_knight_move
from src.ga import solve as solve_ga
from src.ma import solve as solve_ma

RESULTS_DIR = ROOT / "experiments" / "results"
OUTPUT = RESULTS_DIR / "m5_algorithm_benchmark.csv"
FIELDS = [
    "algorithm", "board_size", "start_position", "random_seed", "run_id",
    "success", "tour_valid", "execution_time", "iterations", "nodes_expanded",
    "generations", "fitness", "best_fitness", "visited_count", "coverage_percentage",
    "message",
]


def partial_path_is_valid(path: list[tuple[int, int]], n: int, start: tuple[int, int]) -> bool:
    if not path or path[0] != start or len(path) > n * n or len(set(path)) != len(path):
        return False
    for r, c in path:
        if not is_valid_position(r, c, n):
            return False
    return all(is_knight_move(*path[i - 1], *path[i]) for i in range(1, len(path)))


def run_one(algorithm: str, n: int, start: tuple[int, int], seed: int,
            run_id: int, population_size: int, generations: int) -> dict:
    if not is_valid_position(start[0], start[1], n):
        raise ValueError(f"Start square {start} is outside the {n}x{n} board.")
    feasible, reason = check_tour_feasibility(n, start=start, closed=False)
    if not feasible:
        raise ValueError(f"Infeasible experiment configuration: n={n}, start={start}: {reason}")

    random.seed(seed)
    started = time.perf_counter()
    if algorithm == "Backtracking (Warnsdorff)":
        result = solve_backtracking(n=n, start=start, mode="warnsdorff", timeout=10.0, max_nodes=1_000_000)
    elif algorithm == "Backtracking (Plain)":
        if n > 6:
            raise ValueError("Plain Backtracking is restricted to n <= 6 in the M5 benchmark.")
        result = solve_backtracking(n=n, start=start, mode="plain", timeout=10.0, max_nodes=1_000_000)
    elif algorithm == "Genetic Algorithm (GA)":
        result = solve_ga(n=n, start=start, population_size=population_size, generations=generations)
    elif algorithm == "Memetic Algorithm (MA)":
        result = solve_ma(n=n, start=start, population_size=population_size, generations=generations)
    else:
        raise ValueError(f"Unknown algorithm: {algorithm}")
    measured_time = time.perf_counter() - started

    if "pending implementation" in str(result.message).lower():
        raise RuntimeError(
            f"{algorithm} is not implemented in the currently checked-out branch. "
            "Merge the corresponding feature branch before running the full M5 benchmark."
        )

    path = list(result.path or [])
    path_valid = partial_path_is_valid(path, n, start)
    if not path_valid:
        raise AssertionError(f"{algorithm} returned an invalid partial path (n={n}, seed={seed}).")
    complete_valid = bool(result.success and is_valid_tour(path, n))
    if result.success and not complete_valid:
        raise AssertionError(f"{algorithm} reported success with an invalid tour (n={n}, seed={seed}).")

    history = list(getattr(result, "fitness_history", []) or [])
    final_fitness = len(path) - 1
    best_fitness = max(history) if history else final_fitness
    is_evolutionary = algorithm in ("Genetic Algorithm (GA)", "Memetic Algorithm (MA)")

    return {
        "algorithm": algorithm,
        "board_size": n,
        "start_position": f"({start[0]},{start[1]})",
        "random_seed": seed,
        "run_id": run_id,
        "success": bool(result.success),
        "tour_valid": complete_valid,
        "execution_time": float(result.time_taken if result.time_taken is not None else measured_time),
        "iterations": int(result.iterations),
        "nodes_expanded": "" if is_evolutionary else int(result.iterations),
        "generations": int(result.iterations) if is_evolutionary else "",
        "fitness": final_fitness,
        "best_fitness": best_fitness,
        "visited_count": len(path),
        "coverage_percentage": round(100.0 * len(path) / (n * n), 4),
        "message": str(result.message).replace("\n", " "),
    }


def run_benchmarks(board_sizes: list[int], trials: int, start: tuple[int, int],
                   population_size: int, generations: int, output: Path = OUTPUT) -> list[dict]:
    base_algorithms = ["Backtracking (Warnsdorff)", "Genetic Algorithm (GA)", "Memetic Algorithm (MA)"]
    records = []
    for n in board_sizes:
        algorithms = base_algorithms.copy()
        if n <= 6:
            algorithms.insert(1, "Backtracking (Plain)")
        for algorithm in algorithms:
            for run_id in range(1, trials + 1):
                seed = 42000 + n * 100 + run_id
                row = run_one(algorithm, n, start, seed, run_id, population_size, generations)
                records.append(row)
                print(f"{algorithm:27} n={n:<3} run={run_id:<3} success={str(row['success']):<5} time={row['execution_time']:.6f}s")
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(records)
    print(f"\nSaved {len(records)} records to {output}")
    return records


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--board-sizes", nargs="+", type=int, default=[5, 6, 8])
    parser.add_argument("--trials", type=int, default=20)
    parser.add_argument("--start", nargs=2, type=int, default=[0, 0], metavar=("ROW", "COL"))
    parser.add_argument("--population-size", type=int, default=100)
    parser.add_argument("--generations", type=int, default=500)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    args = parser.parse_args(argv)
    if args.trials < 1 or args.population_size < 2 or args.generations < 1:
        parser.error("trials/generations must be positive and population-size must be at least 2")
    run_benchmarks(args.board_sizes, args.trials, tuple(args.start), args.population_size, args.generations, args.output)


if __name__ == "__main__":
    main()
