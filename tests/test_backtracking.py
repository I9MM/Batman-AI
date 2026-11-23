"""Unit tests for the Backtracking solver and Warnsdorff heuristic."""

import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.backtracking import BacktrackingSolver, solve
from src.board import is_valid_tour


class TestBacktrackingSolver(unittest.TestCase):
    """Test suite for backtracking solver correctness, heuristics, and safeguards."""

    def test_warnsdorff_sizes(self):
        """Test Warnsdorff heuristic across a variety of board sizes."""
        for n in [5, 6, 8, 10, 12, 16, 20]:
            with self.subTest(board_size=n):
                res = solve(n=n, start=(0, 0), mode="warnsdorff")
                self.assertTrue(res.success, f"Failed to solve for n={n}")
                self.assertEqual(len(res.path), n * n)
                self.assertTrue(is_valid_tour(res.path, n), f"Tour invalid for n={n}")

    def test_start_squares_8x8(self):
        """Test different start squares on standard 8x8 chessboard."""
        start_positions = [(0, 0), (3, 3), (0, 3), (7, 7), (2, 5)]
        for start in start_positions:
            with self.subTest(start=start):
                res = solve(n=8, start=start, mode="warnsdorff")
                self.assertTrue(res.success)
                self.assertTrue(is_valid_tour(res.path, 8))
                self.assertEqual(res.path[0], start)

    def test_plain_backtracking_small_board(self):
        """Verify plain (unordered) DFS on n=5."""
        res = solve(n=5, start=(0, 0), mode="plain", timeout=5.0)
        self.assertTrue(res.success)
        self.assertEqual(len(res.path), 25)
        self.assertTrue(is_valid_tour(res.path, 5))

    def test_impossible_sizes(self):
        """Boards of size 2, 3, 4 have no solution and should be rejected immediately."""
        for n in [2, 3, 4]:
            with self.subTest(n=n):
                res = solve(n=n, start=(0, 0))
                self.assertFalse(res.success)
                self.assertEqual(len(res.path), 0)
                self.assertIn("proven mathematically", res.message)

    def test_parity_rejection_5x5(self):
        """For 5x5, starting at odd parity (0, 1) must be rejected mathematically."""
        res = solve(n=5, start=(0, 1))
        self.assertFalse(res.success)
        self.assertIn("color parity", res.message)

    def test_timeout_safeguard(self):
        """Plain search on 8x8 should gracefully terminate when timeout is reached."""
        solver = BacktrackingSolver(mode="plain", timeout=0.1, max_nodes=50_000_000)
        res = solver.solve(n=8, start=(0, 0))
        self.assertFalse(res.success)
        self.assertIn("timed out", res.message)

    def test_node_limit_safeguard(self):
        """Solver should halt when max node expansions are exceeded."""
        solver = BacktrackingSolver(mode="plain", timeout=10.0, max_nodes=100)
        res = solver.solve(n=8, start=(0, 0))
        self.assertFalse(res.success)
        self.assertIn("Node expansion limit", res.message)
        self.assertLessEqual(res.iterations, 110)

    def test_iterative_backtracking(self):
        """Stack-based iterative solver must find a valid tour on 8x8."""
        res = solve(n=8, start=(0, 0), mode="warnsdorff", iterative=True)
        self.assertTrue(res.success)
        self.assertEqual(len(res.path), 64)
        self.assertTrue(is_valid_tour(res.path, 8))

    def test_tie_breaking_options(self):
        """Test secondary degree and no-tie-breaking modes."""
        for tb in ["secondary_degree", "none", "distance_from_center"]:
            with self.subTest(tie_breaker=tb):
                res = solve(n=8, start=(0, 0), mode="warnsdorff", tie_breaker=tb)
                self.assertTrue(res.success)
                self.assertTrue(is_valid_tour(res.path, 8))


if __name__ == "__main__":
    unittest.main()
