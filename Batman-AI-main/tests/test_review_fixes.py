import pytest

import src.backtracking as backtracking
import src.ga as ga
import src.ma as ma
from src.board import check_tour_feasibility, is_valid_tour


@pytest.mark.parametrize("start", [(9, 9), (-1, -1), (8, 0), (0, -2)])
def test_out_of_bounds_start_is_rejected(start):
    ok, reason = check_tour_feasibility(8, start=start)
    assert not ok and "out of bounds" in reason
    for res in (
        backtracking.solve(8, start=start),
        backtracking.solve(8, start=start, closed=True),
        ga.solve(8, start=start, generations=2),
        ma.solve(8, start=start, generations=2),
    ):
        assert not res.success
        assert res.path == []


@pytest.mark.parametrize("n", [6, 8, 10, 12, 16])
@pytest.mark.parametrize("start", [(0, 0), (2, 3)])
def test_closed_tours_found_and_rotated_to_start(n, start):
    res = backtracking.solve(n, start=start, closed=True, timeout=20)
    assert res.success, res.message
    assert res.path[0] == start
    assert is_valid_tour(res.path, n, closed=True)


def test_closed_tour_iterative():
    res = backtracking.solve(14, start=(1, 1), closed=True, iterative=True, timeout=20)
    assert res.success and res.path[0] == (1, 1)
    assert is_valid_tour(res.path, 14, closed=True)


def test_ga_rejects_infeasible_boards():
    res = ga.solve(4, generations=5)
    assert not res.success and res.iterations == 0 and "No knight's tour" in res.message


def test_ga_small_population_does_not_crash():
    res = ga.solve(5, population_size=3, generations=3)
    assert res.path[0] == (0, 0)


def test_unknown_selection_is_an_error():
    with pytest.raises(ValueError):
        ga.GeneticAlgorithmSolver(selection="roulette")
    with pytest.raises(ValueError):
        ma.MemeticAlgorithmSolver(selection="nonsense")


def test_ma_roulette_still_supported():
    res = ma.solve(5, selection="roulette", population_size=10, generations=3)
    assert res.path[0] == (0, 0)


def test_should_stop_cancels_every_solver():
    stop = lambda: True
    assert backtracking.solve(30, mode="plain", should_stop=stop).message == "Search cancelled."
    assert ga.solve(8, generations=500, should_stop=stop).iterations == 1
    assert ma.solve(8, generations=500, should_stop=stop).iterations == 1


@pytest.mark.parametrize("iterative", [False, True])
def test_closed_20x20_without_tie_breaker(iterative):
    res = backtracking.solve(20, start=(0, 0), closed=True, tie_breaker="none",
                             iterative=iterative, timeout=30)
    assert res.success and res.path[0] == (0, 0)
    assert is_valid_tour(res.path, 20, closed=True)
