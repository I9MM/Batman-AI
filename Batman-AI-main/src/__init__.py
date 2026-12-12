"""Knight's Tour Solver package."""

from src.board import (
    Board,
    KNIGHT_MOVES,
    is_valid_position,
    is_knight_move,
    get_legal_moves,
    check_tour_feasibility,
    validate_tour,
    is_valid_tour,
    format_board,
)
from src.result import Result
from src.backtracking import BacktrackingSolver, solve

__all__ = [
    "Board",
    "KNIGHT_MOVES",
    "is_valid_position",
    "is_knight_move",
    "get_legal_moves",
    "check_tour_feasibility",
    "validate_tour",
    "is_valid_tour",
    "format_board",
    "Result",
    "BacktrackingSolver",
    "solve",
]
