"""Unit tests for the Genetic Algorithm (GA) solver."""

import os
import sys
import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.ga import GeneticAlgorithmSolver


def test_random_chromosome_length_and_gene_range():
    solver = GeneticAlgorithmSolver()
    for n in (5, 6, 8):
        chrom = solver._random_chromosome(n)
        assert len(chrom) == n * n - 1
        assert all(0 <= gene <= 7 for gene in chrom)


def is_knight_move(a, b):
    dr = abs(a[0] - b[0])
    dc = abs(a[1] - b[1])
    return (dr, dc) in ((1, 2), (2, 1))


def test_decode_returns_valid_partial_path():
    solver = GeneticAlgorithmSolver()
    n, start = 5, (0, 0)
    for _ in range(50):
        chrom = solver._random_chromosome(n)
        path = solver._decode(chrom, n, start)

        assert path[0] == start
        assert len(path) == len(set(path))
        assert all(0 <= r < n and 0 <= c < n for r, c in path)
        assert all(is_knight_move(path[i], path[i + 1]) for i in range(len(path) - 1))


def test_crossover_preserves_length_and_gene_range():
    solver = GeneticAlgorithmSolver()
    n = 6
    for ctype in ("one_point", "two_point"):
        solver.crossover_type = ctype
        for _ in range(50):
            p1 = solver._random_chromosome(n)
            p2 = solver._random_chromosome(n)
            child = solver._crossover(p1, p2)
            assert len(child) == n * n - 1
            assert all(0 <= gene <= 7 for gene in child)


def test_mutate_preserves_length_range_and_parent():
    solver = GeneticAlgorithmSolver()
    n = 6
    for _ in range(50):
        chrom = solver._random_chromosome(n)
        original = chrom[:]
        mutated = solver._mutate(chrom)
        assert len(mutated) == len(original)
        assert all(0 <= gene <= 7 for gene in mutated)
        assert chrom == original


def test_solve_returns_consistent_result():
    solver = GeneticAlgorithmSolver(population_size=30, generations=20)
    n, start = 5, (0, 0)
    result = solver.solve(n, start)

    assert result.board_size == n
    assert result.start_square == start
    assert result.path[0] == start
    assert len(result.path) == len(set(result.path))
    assert all(is_knight_move(result.path[i], result.path[i + 1]) for i in range(len(result.path) - 1))

    assert len(result.fitness_history) == result.iterations
    hist = result.fitness_history
    assert all(hist[i] <= hist[i + 1] for i in range(len(hist) - 1))


def test_solve_trivial_board_n1():
    result = GeneticAlgorithmSolver().solve(1, (0, 0))
    assert result.success
    assert result.path == [(0, 0)]