import random
import pytest

from src.board import get_legal_moves, is_valid_tour, validate_tour
from src.result import Result
from src.backtracking import solve as solve_backtracking
from src.ga import GeneticAlgorithmSolver
from src.ma import MemeticAlgorithmSolver
from experiments.run_m5_benchmarks import partial_path_is_valid, run_one


def test_move_generator_corner_and_center():
    assert set(get_legal_moves(0, 0, 5)) == {(2, 1), (1, 2)}
    assert len(get_legal_moves(2, 2, 5)) == 8


def test_validator_accepts_known_valid_tour():
    result = solve_backtracking(5, (0, 0), mode="warnsdorff")
    assert result.success
    assert is_valid_tour(result.path, 5)
    assert validate_tour(result.path, 5)[0]


def test_result_metrics_are_consistent():
    result = Result(path=[(0, 0), (2, 1)], success=False, time_taken=0.1,
                    iterations=7, board_size=5, start_square=(0, 0))
    assert result.visited_count == 2
    assert result.total_squares == 25
    assert result.coverage_percentage == 8.0


def test_ga_chromosome_operators_preserve_contract():
    random.seed(123)
    solver = GeneticAlgorithmSolver(population_size=10, generations=2, tournament_size=3)
    if not hasattr(solver, "_random_chromosome"):
        pytest.skip("GA feature branch has not been merged into the current branch")
    chromosome = solver._random_chromosome(5)
    child = solver._mutate(chromosome)
    assert len(chromosome) == len(child) == 24
    assert all(0 <= gene < 8 for gene in child)
    assert len(solver._crossover(chromosome, child)) == 24


def test_ma_local_search_returns_valid_partial_path():
    random.seed(123)
    solver = MemeticAlgorithmSolver(population_size=10, generations=2,
                                   tournament_size=3, local_search_budget=3)
    result = solver.solve(5, (0, 0))
    if "pending implementation" in result.message.lower():
        pytest.skip("MA feature branch has not been merged into the current branch")
    assert result.path[0] == (0, 0)
    assert partial_path_is_valid(result.path, 5, (0, 0))


def test_benchmark_row_contract_for_all_algorithms():
    configs = [
        ("Backtracking (Warnsdorff)", {}),
        ("Backtracking (Plain)", {}),
        ("Genetic Algorithm (GA)", {"population_size": 10, "generations": 2}),
        ("Memetic Algorithm (MA)", {"population_size": 10, "generations": 2}),
    ]
    for algorithm, params in configs:
        try:
            row = run_one(algorithm, 5, (0, 0), 77, 1,
                          params.get("population_size", 10), params.get("generations", 2))
        except RuntimeError as exc:
            if "not implemented" in str(exc).lower():
                pytest.skip("GA/MA feature branches have not been merged into the current branch")
            raise
        assert row["algorithm"] == algorithm
        assert row["board_size"] == 5
        assert row["visited_count"] >= 1
        assert 0 < row["coverage_percentage"] <= 100
        assert row["tour_valid"] is False or row["success"] is True
