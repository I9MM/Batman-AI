import random
import pytest

from src import backtracking, board, ga, ma
from src.gui.validator import validate_inputs
from src.result import Result


def test_knight_moves_consistent():
    assert len(ga.KNIGHT_MOVES) == 8
    assert set(ga.KNIGHT_MOVES) == set(board.KNIGHT_MOVES)


def test_all_solvers_return_valid_result_and_moves():
    random.seed(42)
    results = [
        backtracking.solve(n=5, start=(0, 0), mode="warnsdorff"),
        ga.solve(n=5, start=(0, 0), population_size=20, generations=10),
        ma.solve(n=5, start=(0, 0), population_size=20, generations=20),
    ]

    for res in results:
        assert isinstance(res, Result)
        assert res.board_size == 5
        assert res.start_square == (0, 0)
        assert res.time_taken >= 0.0
        assert res.iterations >= 1
        assert res.path and res.path[0] == (0, 0)
        assert len(set(res.path)) == len(res.path)

        for (r1, c1), (r2, c2) in zip(res.path, res.path[1:]):
            assert 0 <= r2 < 5 and 0 <= c2 < 5
            assert (r2 - r1, c2 - c1) in board.KNIGHT_MOVES


def test_ma_tour_passes_board_validator():
    random.seed(42)
    res = ma.solve(n=5, start=(0, 0), population_size=30, generations=50)
    assert res.success
    assert board.is_valid_tour(res.path, 5, closed=False)


def test_ga_and_ma_fitness_history():
    random.seed(42)
    for run in (ga.solve, ma.solve):
        res = run(n=5, start=(0, 0), population_size=20, generations=15)
        assert len(res.fitness_history) >= 1
        assert all(0 <= fit <= 24 for fit in res.fitness_history)


@pytest.mark.parametrize(
    "n, r, c, closed",
    [
        (1, 0, 0, False),
        (1, 0, 0, True),
        (3, 0, 0, False),
        (4, 0, 0, False),
        (5, 0, 0, False),
        (5, 0, 1, False),
        (5, 0, 0, True),
        (7, 0, 0, False),
        (7, 0, 1, False),
        (9, 1, 2, False),
        (6, 0, 0, True),
        (8, 3, 4, True),
    ],
)
def test_gui_validator_matches_board_rules(n, r, c, closed):
    expected, _ = board.check_tour_feasibility(n, start=(r, c), closed=closed)
    ok, _, parsed = validate_inputs(str(n), str(r), str(c), closed=closed)
    assert ok is expected
    assert parsed == ((n, r, c) if expected else None)


@pytest.mark.parametrize(
    "size_str, row_str, col_str",
    [
        ("abc", "0", "0"),
        ("8", "x", "0"),
        ("0", "0", "0"),
        ("21", "0", "0"),
        ("8", "-1", "0"),
        ("8", "8", "0"),
    ],
)
def test_gui_validator_rejects_bad_inputs(size_str, row_str, col_str):
    ok, msg, parsed = validate_inputs(size_str, row_str, col_str)
    assert not ok
    assert parsed is None
    assert msg