"""Summarize M5 algorithm benchmark CSV and create comparison plots."""
from __future__ import annotations
import argparse
import csv
import math
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "experiments" / "results"
SOURCE = RESULTS / "m5_algorithm_benchmark.csv"


def analyze(source: Path = SOURCE) -> dict:
    with source.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        raise ValueError(f"No benchmark records found in {source}")
    groups = defaultdict(list)
    for row in rows:
        groups[(row["algorithm"], int(row["board_size"]))].append(row)
    summary = []
    for (algorithm, n), items in sorted(groups.items()):
        times = [float(x["execution_time"]) for x in items]
        successes = [str(x["success"]).lower() == "true" for x in items]
        coverage = [float(x["coverage_percentage"]) for x in items]
        iterations = [int(x["iterations"]) for x in items]
        mean_time = sum(times) / len(times)
        std_time = math.sqrt(sum((v - mean_time) ** 2 for v in times) / len(times))
        summary.append({
            "algorithm": algorithm, "board_size": n, "runs": len(items),
            "success_rate": sum(successes) / len(successes),
            "mean_time_seconds": mean_time, "std_time_seconds": std_time,
            "mean_iterations": sum(iterations) / len(iterations),
            "mean_coverage_percentage": sum(coverage) / len(coverage),
        })
    RESULTS.mkdir(parents=True, exist_ok=True)
    out = RESULTS / "m5_summary.csv"
    with out.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(summary[0]))
        writer.writeheader(); writer.writerows(summary)
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        for metric, ylabel, filename in [
            ("success_rate", "Success rate", "m5_success_rate.png"),
            ("mean_time_seconds", "Mean execution time (seconds)", "m5_execution_time.png"),
            ("mean_coverage_percentage", "Mean coverage (%)", "m5_mean_coverage.png"),
        ]:
            fig, ax = plt.subplots()
            for algorithm in sorted({x["algorithm"] for x in summary}):
                points = [x for x in summary if x["algorithm"] == algorithm]
                ax.plot([x["board_size"] for x in points], [x[metric] for x in points], marker="o", label=algorithm)
            ax.set_xlabel("Board size (n x n)"); ax.set_ylabel(ylabel); ax.legend(); ax.grid(True, alpha=0.3)
            fig.tight_layout(); fig.savefig(RESULTS / filename, dpi=160); plt.close(fig)
    except ImportError:
        print("matplotlib is not installed; CSV summary was created without charts.")
    print(f"Saved summary to {out}")
    return {"records": rows, "summary": summary}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=SOURCE)
    analyze(parser.parse_args().input)
