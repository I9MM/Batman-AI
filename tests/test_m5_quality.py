import random
import pytest
from src.gui.validator import validate_inputs

from src.board import get_legal_moves, is_valid_tour, validate_tour
from src.result import Result
from src.backtracking import solve as solve_backtracking
from src.ga import GeneticAlgorithmSolver
from src.ma import MemeticAlgorithmSolver
from src.local_search import (
    repair_chromosome,
    hill_climb,
    apply_local_search,
    _evaluate_fitness,
)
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



def test_repair_chromosome_does_not_reduce_fitness():
    random.seed(123)
    chromosome = [0] * 24
    repaired = repair_chromosome(chromosome, 5, (0, 0), budget=10)
    assert _evaluate_fitness(repaired, 5, (0, 0)) >= _evaluate_fitness(
        chromosome, 5, (0, 0)
    )


def test_hill_climb_does_not_reduce_fitness():
    random.seed(123)
    chromosome = [0] * 24
    improved = hill_climb(chromosome, 5, (0, 0), budget=10)
    assert _evaluate_fitness(improved, 5, (0, 0)) >= _evaluate_fitness(
        chromosome, 5, (0, 0)
    )


def test_local_search_supports_all_strategies():
    random.seed(123)
    chromosome = [0] * 24
    for strategy in ("repair", "hill_climbing", "hill_climb", "both"):
        result = apply_local_search(
            chromosome, 5, (0, 0), strategy=strategy, budget=10
        )
        assert len(result) == len(chromosome)
        assert _evaluate_fitness(result, 5, (0, 0)) >= _evaluate_fitness(
            chromosome, 5, (0, 0)
        )


def test_local_search_rejects_unknown_strategy():
    with pytest.raises(ValueError, match="Unknown local search strategy"):
        apply_local_search([0] * 24, 5, (0, 0), strategy="unknown")


def test_local_search_zero_budget_returns_original():
    chromosome = [0, 1, 2, 3] * 6
    assert repair_chromosome(chromosome, 5, (0, 0), budget=0) == chromosome
    assert hill_climb(chromosome, 5, (0, 0), budget=0) == chromosome


def test_ma_supports_both_learning_modes():
    for mode in ("lamarckian", "baldwinian"):
        solver = MemeticAlgorithmSolver(
            population_size=10,
            generations=5,
            learning_mode=mode,
        )
        result = solver.solve(5)
        assert result.algorithm == "Memetic Algorithm (MA)"
        assert result.board_size == 5
        assert isinstance(result.success, bool)
        assert result.iterations <= 5


def test_ma_rejects_unknown_learning_mode():
    with pytest.raises(ValueError, match="Unknown learning_mode"):
        MemeticAlgorithmSolver(learning_mode="unknown")

def test_gui_validator_rejects_non_integer_inputs():
    valid, message, parsed = validate_inputs("abc", "0", "0")
    assert valid is False
    assert "valid integer" in message
    assert parsed is None


def test_gui_validator_rejects_invalid_board_size():
    valid, message, parsed = validate_inputs("0", "0", "0")
    assert valid is False
    assert "at least 1" in message
    assert parsed is None


def test_gui_validator_rejects_board_above_maximum():
    valid, message, parsed = validate_inputs("21", "0", "0")
    assert valid is False
    assert "Max board size is 20" in message
    assert parsed is None


def test_gui_validator_rejects_out_of_bounds_start():
    valid, message, parsed = validate_inputs("5", "5", "0")
    assert valid is False
    assert "Start square" in message
    assert parsed is None


def test_gui_validator_rejects_mathematically_impossible_board():
    valid, message, parsed = validate_inputs("3", "0", "0")
    assert valid is False
    assert "No knight's tour exists" in message
    assert parsed is None


def test_gui_validator_checks_odd_board_start_parity():
    valid, message, parsed = validate_inputs("5", "0", "1")
    assert valid is False
    assert "parity" in message
    assert parsed is None


def test_gui_validator_accepts_valid_input():
    valid, message, parsed = validate_inputs("5", "0", "0")
    assert valid is True
    assert parsed == (5, 0, 0)


def test_gui_validator_accepts_trivial_board():
    valid, message, parsed = validate_inputs("1", "0", "0")
    assert valid is True
    assert parsed == (1, 0, 0)


def test_gui_validator_rejects_closed_odd_board():
    valid, message, parsed = validate_inputs("5", "0", "0", closed=True)
    assert valid is False
    assert "odd board size" in message
    assert parsed is None        
