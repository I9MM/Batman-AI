"""Standard Result object for Knight's Tour solvers.

Provides a unified data container for performance metrics, paths, and status
across Backtracking, Genetic Algorithms, and Memetic Algorithms.
"""

from dataclasses import dataclass, field
from typing import List, Tuple, Dict, Any, Optional


@dataclass
class Result:
    """Encapsulates the outcome of a knight's tour search algorithm."""

    path: List[Tuple[int, int]]
    success: bool
    time_taken: float
    iterations: int
    fitness_history: List[float] = field(default_factory=list)
    algorithm: str = "Backtracking"
    board_size: int = 8
    start_square: Tuple[int, int] = (0, 0)
    closed: bool = False
    message: str = ""

    @property
    def total_squares(self) -> int:
        """Total number of squares on the board."""
        return self.board_size * self.board_size

    @property
    def visited_count(self) -> int:
        """Number of squares covered by the resulting path."""
        return len(self.path)

    @property
    def coverage_percentage(self) -> float:
        """Percentage of board squares visited."""
        if self.total_squares == 0:
            return 0.0
        return (self.visited_count / self.total_squares) * 100.0

    @property
    def is_closed(self) -> bool:
        """Whether the path forms a valid closed tour."""
        if not self.success or len(self.path) < 2:
            return False
        first_r, first_c = self.path[0]
        last_r, last_c = self.path[-1]
        dr = abs(first_r - last_r)
        dc = abs(first_c - last_c)
        return (dr == 1 and dc == 2) or (dr == 2 and dc == 1)

    def summary(self) -> str:
        """Return a formatted single-line or multi-line summary string."""
        status = "SUCCESS" if self.success else "FAILED"
        lines = [
            f"[{self.algorithm}] {status} - Board {self.board_size}x{self.board_size}",
            f"Visited: {self.visited_count}/{self.total_squares} ({self.coverage_percentage:.1f}%)",
            f"Time: {self.time_taken:.4f}s | Iterations/Generations: {self.iterations:,}",
            f"Status: {self.message}"
        ]
        return "\n".join(lines)

    def to_dict(self) -> Dict[str, Any]:
        """Convert result metadata to dictionary for logging and CSV exports."""
        return {
            "algorithm": self.algorithm,
            "board_size": self.board_size,
            "start_square": f"({self.start_square[0]},{self.start_square[1]})",
            "success": self.success,
            "closed": self.closed,
            "is_closed": self.is_closed,
            "visited_count": self.visited_count,
            "total_squares": self.total_squares,
            "coverage_percentage": round(self.coverage_percentage, 2),
            "time_taken": round(self.time_taken, 6),
            "iterations": self.iterations,
            "message": self.message,
            "path_length": len(self.path),
        }
