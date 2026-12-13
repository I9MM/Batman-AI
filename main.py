"""Main entry point for the Knight's Tour Problem Solver.

Supports command-line execution, automated benchmarking, running tests,
and launching the interactive visualizer.
"""

import argparse
import sys
from src.board import format_board, is_valid_tour
from src.result import Result
import src.backtracking as backtracking
import src.ga as ga
import src.ma as ma

def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Knight's Tour Problem Solver using Backtracking, GA, and MA.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("-n", "--size", type=int, default=8, help="Board dimension (n x n)")
    parser.add_argument(
        "--start",
        type=str,
        default="0,0",
        help="Start coordinate formatted as 'row,col' (0-indexed)",
    )
    parser.add_argument(
        "--algo",
        type=str,
        default="warnsdorff",
        choices=["warnsdorff", "plain", "ga", "ma"],
        help="Algorithm to solve the tour",
    )
    parser.add_argument("--closed", action="store_true", help="Find a closed (re-entrant) tour")
    parser.add_argument(
        "--iterative", action="store_true", help="Use stack-based iterative DFS for backtracking"
    )
    parser.add_argument(
        "--tie-breaker",
        type=str,
        default="distance_from_center",
        choices=["distance_from_center", "secondary_degree", "none"],
        help="Tie-breaking heuristic for Warnsdorff algorithm",
    )
    parser.add_argument("--timeout",type=float,default=10.0,help="Search timeout in seconds (Backtracking only)")
    parser.add_argument("--gui", action="store_true", help="Launch interactive graphical interface")
    parser.add_argument("--benchmark", action="store_true", help="Run comparative benchmark suite")
    parser.add_argument("--test", action="store_true", help="Run full project test suite")

    return parser.parse_args()

def main() -> None:
    args = parse_arguments()

    if args.gui:
        try:
            from src.gui.app import main as run_gui

            run_gui()
            return
        except ImportError as e:
            print(f"Error launching GUI: {e}")
            sys.exit(1)

    if args.benchmark:
        try:
            from experiments.run_m5_benchmarks import main as run_benchmarks
            run_benchmarks([])
        except ImportError:
            from experiments.benchmark import run_benchmark
            run_benchmark()
        return

    if args.test:
        try:
            import pytest
            sys.exit(pytest.main(["tests", "-v"]))
        except ImportError:
            import unittest
            loader = unittest.TestLoader()
            suite = loader.discover("tests")
            runner = unittest.TextTestRunner(verbosity=2)
            test_result = runner.run(suite)
            sys.exit(0 if test_result.wasSuccessful() else 1)

    try:
        parts = args.start.split(",")
        start_coord = (int(parts[0].strip()), int(parts[1].strip()))
    except (ValueError, IndexError):
        print(f"Invalid --start argument: '{args.start}'. Expected 'row,col', e.g. '0,0'")
        sys.exit(1)

    if args.closed and args.algo in ("ga", "ma"):
        print("--closed is only supported by the backtracking algorithms (warnsdorff, plain).")
        sys.exit(1)
        
    if args.algo in ("ga", "ma") and args.timeout != 10.0:
        print("Note: --timeout applies to Backtracking only; GA/MA stop at their generation limit.")

    print("=" * 60)
    print(f"Knight's Tour Solver | Board: {args.size}x{args.size} | Start: {start_coord}")
    print(f"Algorithm: {args.algo.upper()} | Closed: {args.closed}")
    print("=" * 60)

    res: Result
    if args.algo in ("warnsdorff", "plain"):
        res = backtracking.solve(
            n=args.size,
            start=start_coord,
            mode=args.algo,
            tie_breaker=args.tie_breaker,
            timeout=args.timeout,
            closed=args.closed,
            iterative=args.iterative,
        )
    elif args.algo == "ga":
        res = ga.solve(n=args.size, start=start_coord)
    else:
        res = ma.solve(n=args.size, start=start_coord)

    print("\n" + res.summary())

    if res.success:
        print("\nBoard Move Order:")
        print(format_board(args.size, res.path))
        print(f"\nTour Validation: {'VALID' if is_valid_tour(res.path, args.size, closed=args.closed) else 'INVALID'}")
    else:
        if res.path:
            print(f"\nBest partial path covers {len(res.path)} squares.")

if __name__ == "__main__":
    main()