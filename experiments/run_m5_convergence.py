"""Collect GA/MA per-generation best-fitness histories for genuine convergence plots."""
from __future__ import annotations

import argparse
import csv
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.board import check_tour_feasibility
from src.ga import solve as solve_ga
from src.ma import solve as solve_ma


def _mean_curve(rows, n, algorithm):
    """Calculate the mean best-fitness curve, carrying final values forward.

    Runs that finish early remain represented in later generations by their
    last recorded fitness, avoiding survivorship bias in the average.
    """
    by_run = {}
    for row in rows:
        if int(row["board_size"]) == n and row["algorithm"] == algorithm:
            by_run.setdefault(row["run_id"], []).append(float(row["best_fitness"]))

    if not by_run:
        return by_run, []

    max_length = max(len(values) for values in by_run.values())
    means = []
    for generation in range(max_length):
        generation_values = [
            values[min(generation, len(values) - 1)]
            for values in by_run.values()
            if values
        ]
        means.append(sum(generation_values) / len(generation_values))

    return by_run, means


def plot_histories(rows, output_dir):
    """Plot GA and MA convergence using comparable generation axes."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    colors = {"GA": "#1f77b4", "MA": "#ff7f0e"}

    for n in sorted({int(row["board_size"]) for row in rows}):
        fig, axes = plt.subplots(1, 3, figsize=(16, 4.6))

        for algorithm in ("GA", "MA"):
            by_run, means = _mean_curve(rows, n, algorithm)
            if not means:
                continue

            axes[0].plot(
                range(1, len(means) + 1),
                means,
                color=colors[algorithm],
                label=f"{algorithm} (mean of runs)",
            )

            axis = axes[1] if algorithm == "GA" else axes[2]
            for run_id, values in sorted(by_run.items()):
                axis.plot(
                    range(1, len(values) + 1),
                    values,
                    marker="o" if algorithm == "MA" else None,
                    markersize=4,
                    alpha=0.85,
                    label=f"run {run_id}",
                )

            # Use the same x-axis scale for GA and MA; do not visually
            # exaggerate the MA curve by zooming it to only a few generations.
            axis.set_xlim(0, max(200, len(means)))
            axis.set_title(f"{algorithm} alone - {n}×{n}")

        axes[0].set_title(f"GA vs MA convergence - {n}×{n}")
        for axis in axes:
            axis.axhline(
                n * n - 1,
                linestyle="--",
                color="grey",
                label="Complete-tour fitness",
            )
            axis.set_xlabel("Generation")
            axis.set_ylabel("Best fitness (valid moves)")
            axis.grid(True, alpha=0.3)
            axis.legend(fontsize=8)

        fig.tight_layout()
        fig.savefig(output_dir / f"m5_convergence_n{n}.png", dpi=180)
        plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sizes", nargs="+", type=int, default=[5, 6, 8])
    parser.add_argument("--trials", type=int, default=20)
    parser.add_argument("--population", type=int, default=100)
    parser.add_argument("--generations", type=int, default=500)
    parser.add_argument("--start", nargs=2, type=int, default=[0, 0])
    parser.add_argument(
        "--plot-only",
        action="store_true",
        help="Redraw the plots from the saved CSV without running new experiments",
    )
    args = parser.parse_args()

    output_dir = ROOT / "experiments" / "results"
    output_dir.mkdir(parents=True, exist_ok=True)
    history_path = output_dir / "m5_convergence_history.csv"

    if args.plot_only:
        with history_path.open(newline="", encoding="utf-8") as file:
            rows = list(csv.DictReader(file))
        plot_histories(rows, output_dir)
        print("Plots redrawn from", history_path)
        return

    rows = []
    for n in args.sizes:
        start = tuple(args.start)
        feasible, reason = check_tour_feasibility(n, start=start, closed=False)
        if not feasible:
            print(f"Skip n={n}: {reason}")
            continue

        for name, solver in (("GA", solve_ga), ("MA", solve_ma)):
            for run in range(1, args.trials + 1):
                seed = 42000 + n * 100 + run
                random.seed(seed)
                result = solver(
                    n=n,
                    start=start,
                    population_size=args.population,
                    generations=args.generations,
                )
                history = list(result.fitness_history)
                if not history:
                    raise RuntimeError(
                        f"{name} returned no fitness history for n={n}, run={run}"
                    )

                for generation, fitness in enumerate(history, 1):
                    rows.append(
                        {
                            "algorithm": name,
                            "board_size": n,
                            "start_position": str(start),
                            "seed": seed,
                            "run_id": run,
                            "generation": generation,
                            "best_fitness": fitness,
                            "target_fitness": n * n - 1,
                            "success": result.success,
                        }
                    )

                print(
                    f"{name} n={n} run={run}: success={result.success}, "
                    f"generations={len(history)}, best={max(history)}"
                )

    if not rows:
        raise SystemExit("No histories collected")

    with history_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    plot_histories(rows, output_dir)
    print(f"Saved raw histories to {history_path}")


if __name__ == "__main__":
    main()
