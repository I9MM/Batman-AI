"""Parameter and heuristic study: how tie-breakers, GA parameters and MA settings change the results.

Usage: python experiments/run_parameter_study.py [--quick]
Writes experiments/results/param_*.csv. Every run uses a fixed seed and every returned
tour is checked with is_valid_tour, so the study is reproducible.
"""
from __future__ import annotations

import argparse
import csv
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.backtracking import solve as solve_backtracking
from src.board import is_valid_tour
from src.ga import solve as solve_ga
from src.ma import solve as solve_ma

RESULTS = ROOT / "experiments" / "results"
FIELDS = ["study", "config", "board_size", "start_position", "seed", "success",
          "tour_valid", "execution_time", "iterations", "visited_count", "coverage_percentage"]


def record(rows, study, config, n, start, seed, result):
    valid = bool(result.success and is_valid_tour(result.path, n))
    if result.success and not valid:
        raise RuntimeError(f"{study}/{config}: solver claimed an invalid tour")
    rows.append({
        "study": study, "config": config, "board_size": n, "start_position": f"{start[0]},{start[1]}",
        "seed": seed, "success": int(result.success), "tour_valid": int(valid),
        "execution_time": round(result.time_taken, 6), "iterations": result.iterations,
        "visited_count": result.visited_count, "coverage_percentage": round(result.coverage_percentage, 3),
    })
    print(f"{study:10s} {config:28s} n={n:<3d} start={start} seed={seed} ok={int(result.success)} "
          f"it={result.iterations} t={result.time_taken:.3f}s cov={result.coverage_percentage:.1f}", flush=True)


def tie_breaker_study(rows, sizes):
    """Warnsdorff backtracking with each tie-breaking rule, several boards and start squares."""
    for n in sizes:
        starts = [(0, 0), (0, 1), (1, 2), (n // 2, n // 2), (n - 1, n - 2)]
        for tb in ["none", "distance_from_center", "secondary_degree"]:
            for start in starts:
                res = solve_backtracking(n, start, mode="warnsdorff", tie_breaker=tb,
                                         timeout=10.0, max_nodes=1_000_000, iterative=True)
                record(rows, "tiebreak", tb, n, start, 0, res)


def ga_study(rows, seeds, n=8):
    """One-factor-at-a-time study of GA parameters around a base configuration."""
    base = dict(population_size=100, generations=200, mutation_rate=0.05, crossover_rate=0.8,
                selection="tournament", crossover_type="two_point")
    variants = [("base (pop 100, mut 0.05)", {})]
    variants += [(f"mutation {m}", {"mutation_rate": m}) for m in (0.01, 0.2)]
    variants += [(f"population {p}", {"population_size": p}) for p in (50, 200)]
    variants += [("one-point crossover", {"crossover_type": "one_point"}),
                 ("top-pool selection", {"selection": "top_pool"})]
    for name, change in variants:
        for seed in seeds:
            random.seed(seed)
            res = solve_ga(n, (0, 0), **{**base, **change})
            record(rows, "ga", name, n, (0, 0), seed, res)


def ma_strategy_study(rows, seeds, sizes):
    """Local search strategy x learning mode for the Memetic Algorithm."""
    for n in sizes:
        for strategy in ["repair", "hill_climbing", "both"]:
            for mode in ["lamarckian", "baldwinian"]:
                for seed in seeds:
                    random.seed(seed)
                    res = solve_ma(n, (0, 0), population_size=50, generations=100,
                                   local_search_budget=20, local_search_strategy=strategy,
                                   learning_mode=mode)
                    record(rows, "ma_strategy", f"{strategy} + {mode}", n, (0, 0), seed, res)


def ma_budget_study(rows, seeds, sizes):
    """Effect of the local search budget (repair, Lamarckian)."""
    for n in sizes:
        for budget in (5, 20, 64):
            for seed in seeds:
                random.seed(seed)
                res = solve_ma(n, (0, 0), population_size=50, generations=100,
                               local_search_budget=budget)
                record(rows, "ma_budget", f"budget {budget}", n, (0, 0), seed, res)


def elitism_study(rows, seeds):
    """Effect of survivors (elitism_count) on the GA (8x8) and the MA (10x10)."""
    for elite in (0, 2, 10):
        for seed in seeds:
            random.seed(seed)
            res = solve_ga(8, (0, 0), population_size=100, generations=200, elitism_count=elite)
            record(rows, "elitism", f"GA elitism {elite}", 8, (0, 0), seed, res)
        for seed in seeds:
            random.seed(seed)
            res = solve_ma(10, (0, 0), population_size=50, generations=100, elitism_count=elite)
            record(rows, "elitism", f"MA elitism {elite}", 10, (0, 0), seed, res)


FACTORS = [
    ("Parents' selection", [("tournament", {"selection": "tournament"}), ("top_pool", {"selection": "top_pool"}), ("roulette", {"selection": "roulette"})]),
    ("Crossover", [("one_point", {"crossover_type": "one_point"}), ("two_point", {"crossover_type": "two_point"})]),
    ("Mutation rate", [("0.005", {"mutation_rate": 0.005}), ("0.05", {"mutation_rate": 0.05}), ("0.20", {"mutation_rate": 0.2})]),
    ("Population size", [("20", {"population_size": 20}), ("50", {"population_size": 50}), ("100", {"population_size": 100})]),
    ("Local search", [("none (GA)", None), ("repair", {"local_search_strategy": "repair"}), ("hill_climbing", {"local_search_strategy": "hill_climbing"}),
                      ("both", {"local_search_strategy": "both"}), ("repair, budget 5", {"local_search_budget": 5}), ("repair, budget 64", {"local_search_budget": 64})]),
    ("Survivors & elitism", [("elitism 0", {"elitism_count": 0}), ("elitism 2", {"elitism_count": 2}), ("elitism 10", {"elitism_count": 10}),
                             ("lamarckian", {"learning_mode": "lamarckian"}), ("baldwinian", {"learning_mode": "baldwinian"})]),
]
GA_KEYS = {"selection", "crossover_type", "mutation_rate", "population_size", "elitism_count"}


def factor_study(rows, seeds):
    """Six evolutionary factors, one changed at a time. GA on 8x8 (200 gen.), MA on 10x10 (100 gen.); base population 50."""
    for factor, values in FACTORS:
        for label, kw in values:
            for alg in ("GA", "MA"):
                if alg == "GA" and (kw is None or not set(kw) <= GA_KEYS or kw.get("selection") == "roulette"):
                    continue
                if alg == "MA" and kw is None:
                    n, gen, fn, kw2 = 10, 100, solve_ga, {}
                elif alg == "GA":
                    n, gen, fn, kw2 = 8, 200, solve_ga, kw
                else:
                    n, gen, fn, kw2 = 10, 100, solve_ma, kw
                args = {"population_size": 50, "generations": gen, **kw2}
                for seed in seeds:
                    random.seed(seed)
                    res = fn(n, (0, 0), **args)
                    record(rows, f"{alg}|{factor}", label, n, (0, 0), seed, res)


def ma_paper_study(rows, seeds, n=8):
    """Our default MA against the Al-Gharaibeh et al. (2007) baseline settings."""
    configs = {
        "our default (tournament, budget 20)": dict(population_size=100, generations=500),
        "paper baseline (roulette, budget 64)": dict(
            population_size=50, generations=50, crossover_rate=0.9, mutation_rate=0.005,
            selection="roulette", crossover_type="one_point", skip_invalid=False,
            local_search_budget=64),
    }
    for name, cfg in configs.items():
        for seed in seeds:
            random.seed(seed)
            res = solve_ma(n, (0, 0), **cfg)
            record(rows, "ma_paper", name, n, (0, 0), seed, res)


def write(rows, name):
    RESULTS.mkdir(parents=True, exist_ok=True)
    path = RESULTS / name
    with path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    print("wrote", path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true", help="fewer seeds and sizes")
    ap.add_argument("--only", choices=["elitism", "factors"], help="run a single study")
    args = ap.parse_args()
    seeds = [101, 202, 303] if args.quick else [101, 202, 303, 404, 505]
    if args.only == "elitism":
        rows = []
        elitism_study(rows, seeds)
        write(rows, "param_elitism.csv")
        return
    if args.only == "factors":
        rows = []
        factor_study(rows, seeds)
        write(rows, "param_factors.csv")
        return

    rows = []
    tie_breaker_study(rows, [8, 16, 24, 32] if args.quick else [8, 16, 24, 32, 40, 50])
    write(rows, "param_tiebreak.csv")

    rows = []
    ga_study(rows, seeds)
    write(rows, "param_ga.csv")

    rows = []
    ma_strategy_study(rows, seeds, [6, 8] if args.quick else [6, 8, 10])
    write(rows, "param_ma_strategy.csv")

    rows = []
    ma_budget_study(rows, seeds, [10, 12])
    write(rows, "param_ma_budget.csv")

    rows = []
    ma_paper_study(rows, seeds)
    write(rows, "param_ma_paper.csv")

    rows = []
    elitism_study(rows, seeds)
    write(rows, "param_elitism.csv")

    rows = []
    factor_study(rows, seeds)
    write(rows, "param_factors.csv")


if __name__ == "__main__":
    main()
