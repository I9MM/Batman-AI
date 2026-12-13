"""Unit tests for Board utilities, knight moves, and tour validators."""

import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.board import (
    Board,
    KNIGHT_MOVES,
    is_valid_position,
    is_knight_move,
    get_legal_moves,
    check_tour_feasibility,
    validate_tour,
    is_valid_tour,
)

class TestBoardUtils(unittest.TestCase):
    """Test suite for coordinate math, moves, and board representations."""

    def test_knight_moves_count(self):
        """Standard chess knight must have exactly 8 possible delta vectors."""
        self.assertEqual(len(KNIGHT_MOVES), 8)
        for dr, dc in KNIGHT_MOVES:
            self.assertTrue((abs(dr) == 1 and abs(dc) == 2) or (abs(dr) == 2 and abs(dc) == 1))

    def test_is_valid_position(self):
        """Verify boundary checks on an 8x8 board."""
        self.assertTrue(is_valid_position(0, 0, 8))
        self.assertTrue(is_valid_position(7, 7, 8))
        self.assertTrue(is_valid_position(3, 4, 8))
        self.assertFalse(is_valid_position(-1, 0, 8))
        self.assertFalse(is_valid_position(0, -1, 8))
        self.assertFalse(is_valid_position(8, 0, 8))
        self.assertFalse(is_valid_position(0, 8, 8))

    def test_is_knight_move(self):
        """Verify legal knight jumps."""
        self.assertTrue(is_knight_move(0, 0, 1, 2))
        self.assertTrue(is_knight_move(0, 0, 2, 1))
        self.assertTrue(is_knight_move(4, 4, 2, 3))
        self.assertTrue(is_knight_move(4, 4, 6, 5))
        self.assertFalse(is_knight_move(0, 0, 1, 1))
        self.assertFalse(is_knight_move(0, 0, 0, 2))
        self.assertFalse(is_knight_move(0, 0, 0, 0))

    def test_legal_moves_corners_and_center(self):
        """Corner has 2 moves; center of 8x8 has 8 moves."""
        corner_moves = get_legal_moves(0, 0, 8)
        self.assertEqual(len(corner_moves), 2)
        self.assertIn((1, 2), corner_moves)
        self.assertIn((2, 1), corner_moves)

        center_moves = get_legal_moves(3, 3, 8)
        self.assertEqual(len(center_moves), 8)

    def test_check_tour_feasibility(self):
        """Verify mathematical existence criteria."""
        feasible, _ = check_tour_feasibility(1)
        self.assertTrue(feasible)

        for n in [2, 3, 4]:
            feasible, msg = check_tour_feasibility(n)
            self.assertFalse(feasible)
            self.assertIn(f"n={n}", msg)

        feasible, _ = check_tour_feasibility(5, start=(0, 0))
        self.assertTrue(feasible)
        feasible, msg = check_tour_feasibility(5, start=(0, 1))
        self.assertFalse(feasible)
        self.assertIn("color parity", msg)

        feasible, msg = check_tour_feasibility(5, closed=True)
        self.assertFalse(feasible)
        feasible, msg = check_tour_feasibility(7, closed=True)
        self.assertFalse(feasible)

        feasible, _ = check_tour_feasibility(6, closed=True)
        self.assertTrue(feasible)
        feasible, _ = check_tour_feasibility(8, closed=True)
        self.assertTrue(feasible)

    def test_board_class_operations(self):
        """Verify stateful Board class placement and backtracking."""
        board = Board(5)
        self.assertEqual(board.total_squares, 25)
        self.assertTrue(board.place_knight(0, 0))
        self.assertEqual(len(board.path), 1)

        self.assertFalse(board.place_knight(1, 1))
        self.assertFalse(board.place_knight(0, 0))

        self.assertTrue(board.place_knight(1, 2))
        self.assertEqual(len(board.path), 2)

        removed = board.remove_last()
        self.assertEqual(removed, (1, 2))
        self.assertEqual(len(board.path), 1)
    def test_odd_board_parity_and_n1_closed(self):
        feasible, _ = check_tour_feasibility(1, closed=True)
        self.assertFalse(feasible)

        for n in (7, 9, 11):
            ok_even, _ = check_tour_feasibility(n, start=(0, 0), closed=False)
            self.assertTrue(ok_even)
            ok_even2, _ = check_tour_feasibility(n, start=(2, 2), closed=False)
            self.assertTrue(ok_even2)

            ok_odd, _ = check_tour_feasibility(n, start=(0, 1), closed=False)
            self.assertFalse(ok_odd)
            ok_odd2, _ = check_tour_feasibility(n, start=(1, 2), closed=False)
            self.assertFalse(ok_odd2)

class TestTourValidation(unittest.TestCase):
    """Test suite for the is_valid_tour and validate_tour functions."""

    def test_trivial_1x1(self):
        self.assertTrue(is_valid_tour([(0, 0)], 1))
        self.assertFalse(is_valid_tour([(0, 1)], 1))
        self.assertFalse(is_valid_tour([], 1))

    def test_incomplete_path(self):
        path = [(0, 0), (1, 2), (3, 3)]
        valid, reason = validate_tour(path, 5)
        self.assertFalse(valid)
        self.assertIn("covers 3 of 25", reason)

    def test_out_of_bounds_move(self):
        path = [(0, 0), (1, 2), (2, 4), (0, 5)]
        valid, reason = validate_tour(path, 5)
        self.assertFalse(valid)

    def test_duplicate_square(self):
        path = [(0, 0), (1, 2), (0, 0)] + [(r, c) for r in range(5) for c in range(5)][:22]
        valid, reason = validate_tour(path, 5)
        self.assertFalse(valid)
        self.assertIn("visited multiple times", reason)

    def test_illegal_jump_between_steps(self):
        path = [(0, 0), (0, 1)] + [(r, c) for r in range(5) for c in range(5)][2:]
        valid, reason = validate_tour(path, 5)
        self.assertFalse(valid)
        self.assertIn("Illegal knight move", reason)

    def test_closed_tour_validation(self):
        valid_n1, reason_n1 = validate_tour([(0, 0)], 1, closed=True)
        self.assertFalse(valid_n1)
        self.assertTrue(len(reason_n1) > 0)
        self.assertFalse(is_valid_tour([(0, 0)], 1, closed=True))

        
        open_5x5 = [
            (0, 0), (1, 2), (0, 4), (2, 3), (4, 4),
            (3, 2), (4, 0), (2, 1), (0, 2), (1, 0),
            (3, 1), (4, 3), (2, 4), (0, 3), (1, 1),
            (3, 0), (4, 2), (3, 4), (1, 3), (0, 1),
            (2, 0), (4, 1), (3, 3), (1, 4), (2, 2),
        ]
        self.assertTrue(is_valid_tour(open_5x5, 5, closed=False))
        valid_closed_5, reason_5 = validate_tour(open_5x5, 5, closed=True)
        self.assertFalse(valid_closed_5)
        self.assertTrue(len(reason_5) > 0)
        self.assertFalse(is_valid_tour(open_5x5, 5, closed=True))

        
        half = [
            (0, 0), (1, 2), (0, 4), (2, 5), (4, 4), (5, 2),
            (4, 0), (3, 2), (1, 3), (0, 5), (2, 4), (4, 5),
            (5, 3), (4, 1), (2, 0), (0, 1), (2, 2), (3, 4),
        ]
        closed_6x6 = half + [(5 - r, 5 - c) for r, c in half]
        valid_closed_6, _ = validate_tour(closed_6x6, 6, closed=True)
        self.assertTrue(valid_closed_6)
        self.assertTrue(is_valid_tour(closed_6x6, 6, closed=True))
        
if __name__ == "__main__":
    unittest.main()
