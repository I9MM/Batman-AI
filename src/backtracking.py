"""Backtracking Search Algorithm for the Knight's Tour problem.

Implements plain Depth-First Search (DFS) and heuristic-guided DFS using
Warnsdorff's algorithm with configurable tie-breaking strategies. Includes
iteration/recursion guards, execution timeout, and closed-tour enforcement.
"""

import sys
import time
from typing import List, Tuple, Optional, Callable
from src.board import (
    KNIGHT_MOVES,
    is_valid_position,
    is_knight_move,
    check_tour_feasibility,
    is_valid_tour,
)
from src.result import Result


class BacktrackingSolver:
    """Solves the Knight's Tour problem using backtracking and Warnsdorff's heuristic."""

    def __init__(
        self,
        mode: str = "warnsdorff",
        tie_breaker: str = "distance_from_center",
        timeout: float = 10.0,
        max_nodes: int = 1_000_000,
        closed: bool = False,
    ) -> None:
        """Initialize the solver configuration.

        Args:
            mode: 'warnsdorff' for heuristic-ordered DFS, or 'plain' for unordered DFS.
            tie_breaker: Strategy for breaking Warnsdorff ties:
                         'distance_from_center', 'secondary_degree', or 'none'.
            timeout: Maximum allowed search duration in seconds.
            max_nodes: Maximum node/state expansions before stopping.
            closed: If True, search specifically for a closed (re-entrant) tour.
        """
        self.mode = mode.lower()
        self.tie_breaker = tie_breaker.lower()
        self.timeout = timeout
        self.max_nodes = max_nodes
        self.closed = closed

        self.nodes_explored = 0
        self.start_time = 0.0
        self.timed_out = False
        self.node_limit_reached = False
        self.best_path: List[Tuple[int, int]] = []

    def _degree(self, r: int, c: int, n: int, visited: List[List[bool]]) -> int:
        """Count unvisited legal knight moves from square (r, c)."""
        count = 0
        for dr, dc in KNIGHT_MOVES:
            nr, nc = r + dr, c + dc
            if 0 <= nr < n and 0 <= nc < n and not visited[nr][nc]:
                count += 1
        return count

    def _secondary_degree(self, r: int, c: int, n: int, visited: List[List[bool]]) -> int:
        """Sum of onward degrees of all unvisited neighbors (Arnd's / Pohl's heuristic)."""
        total = 0
        for dr, dc in KNIGHT_MOVES:
            nr, nc = r + dr, c + dc
            if 0 <= nr < n and 0 <= nc < n and not visited[nr][nc]:
                total += self._degree(nr, nc, n, visited)
        return total

    def _dist_from_center(self, r: int, c: int, n: int) -> float:
        """Calculate squared Euclidean distance from the board center.

        Higher distance means the square is closer to corners/edges.
        """
        center = (n - 1) / 2.0
        return (r - center) ** 2 + (c - center) ** 2

    def _get_ordered_moves(
        self,
        curr_r: int,
        curr_c: int,
        n: int,
        visited: List[List[bool]],
        step: int,
        start_square: Tuple[int, int],
    ) -> List[Tuple[int, int]]:
        """Retrieve and order available moves according to the selected mode and heuristic."""
        # Find all unvisited legal moves
        candidates: List[Tuple[int, int]] = []
        for dr, dc in KNIGHT_MOVES:
            nr, nc = curr_r + dr, curr_c + dc
            if 0 <= nr < n and 0 <= nc < n and not visited[nr][nc]:
                candidates.append((nr, nc))

        if not candidates or self.mode == "plain":
            return candidates

        # Warnsdorff's heuristic
        total_squares = n * n
        is_last_step = (step == total_squares - 1)

        scored_candidates = []
        for nr, nc in candidates:
            deg = self._degree(nr, nc, n, visited)

            # In closed tour mode, at the second-to-last step, ensure the candidate can reach start
            if self.closed and is_last_step:
                can_reach_start = is_knight_move(nr, nc, start_square[0], start_square[1])
                priority = 0 if can_reach_start else 100
                scored_candidates.append(((priority, deg, 0.0), (nr, nc)))
                continue

            if self.tie_breaker == "distance_from_center":
                # Furthest from center preferred first (negated distance for ascending sort)
                tie_val = -self._dist_from_center(nr, nc, n)
            elif self.tie_breaker == "secondary_degree":
                # Smallest secondary degree preferred
                tie_val = float(self._secondary_degree(nr, nc, n, visited))
            else:
                tie_val = 0.0

            scored_candidates.append(((deg, tie_val), (nr, nc)))

        # Sort ascending: lowest degree first; if tied, use tie_val
        scored_candidates.sort(key=lambda item: item[0])
        return [cand for _, cand in scored_candidates]

    def solve(
        self,
        n: int,
        start: Tuple[int, int] = (0, 0),
        iterative: bool = False,
        step_callback: Optional[Callable[[int, int, int], None]] = None,
    ) -> Result:
        """Execute the backtracking search for a knight's tour.

        Args:
            n: Board size (n x n).
            start: Starting square as (row, col).
            iterative: Use explicit stack-based DFS if True, else recursive DFS.
            step_callback: Optional callback invoked on each step (r, c, step_number).

        Returns:
            Result instance with path, timings, and status metrics.
        """
        # Validate mathematical feasibility upfront
        feasible, reason = check_tour_feasibility(n, start=start, closed=self.closed)
        if not feasible:
            return Result(
                path=[],
                success=False,
                time_taken=0.0,
                iterations=0,
                algorithm=f"Backtracking ({self.mode.capitalize()})",
                board_size=n,
                start_square=start,
                closed=self.closed,
                message=reason,
            )

        if n == 1:
            return Result(
                path=[start],
                success=True,
                time_taken=0.0,
                iterations=1,
                algorithm=f"Backtracking ({self.mode.capitalize()})",
                board_size=1,
                start_square=start,
                closed=self.closed,
                message="Trivial 1x1 tour found.",
            )

        self.nodes_explored = 0
        self.start_time = time.perf_counter()
        self.timed_out = False
        self.node_limit_reached = False
        self.best_path = []

        total_squares = n * n
        visited = [[False] * n for _ in range(n)]

        # Adjust recursion limit safely for deep recursive searches
        required_recursion_depth = total_squares + 50
        prev_recursion_limit = sys.getrecursionlimit()
        if required_recursion_depth > prev_recursion_limit:
            sys.setrecursionlimit(required_recursion_depth)

        path: List[Tuple[int, int]] = []

        try:
            if iterative:
                success = self._solve_iterative(n, start, total_squares, path, step_callback)
            else:
                visited[start[0]][start[1]] = True
                path.append(start)
                if step_callback:
                    step_callback(start[0], start[1], 1)
                success = self._solve_recursive(n, start, 1, total_squares, visited, path, start, step_callback)
        finally:
            sys.setrecursionlimit(prev_recursion_limit)

        elapsed = time.perf_counter() - self.start_time

        final_path = path if success else self.best_path
        if success:
            msg = f"Complete {'closed' if self.closed else 'open'} tour found."
        elif self.timed_out:
            msg = f"Search timed out after {elapsed:.2f}s (explored {self.nodes_explored:,} nodes)."
        elif self.node_limit_reached:
            msg = f"Node expansion limit ({self.max_nodes:,}) reached."
        else:
            msg = "Exhaustive search finished; no valid tour exists from this configuration."

        return Result(
            path=final_path,
            success=success,
            time_taken=elapsed,
            iterations=self.nodes_explored,
            algorithm=f"Backtracking ({self.mode.capitalize()})",
            board_size=n,
            start_square=start,
            closed=self.closed,
            message=msg,
        )

    def _check_limits(self) -> bool:
        """Verify execution time and node expansion limits."""
        self.nodes_explored += 1

        if self.nodes_explored >= self.max_nodes:
            self.node_limit_reached = True
            return True

        # Check timeout periodically (every 500 nodes to reduce clock syscall overhead)
        if (self.nodes_explored & 511) == 0:
            if (time.perf_counter() - self.start_time) >= self.timeout:
                self.timed_out = True
                return True

        return False

    def _solve_recursive(
        self,
        n: int,
        curr: Tuple[int, int],
        step: int,
        total_squares: int,
        visited: List[List[bool]],
        path: List[Tuple[int, int]],
        start_square: Tuple[int, int],
        step_callback: Optional[Callable[[int, int, int], None]],
    ) -> bool:
        """Recursive DFS implementation with backtracking."""
        if len(path) > len(self.best_path):
            self.best_path = list(path)

        if step == total_squares:
            if self.closed:
                # Must be able to jump back to start
                return is_knight_move(curr[0], curr[1], start_square[0], start_square[1])
            return True

        if self._check_limits():
            return False

        moves = self._get_ordered_moves(curr[0], curr[1], n, visited, step, start_square)

        for nr, nc in moves:
            visited[nr][nc] = True
            path.append((nr, nc))
            if step_callback:
                step_callback(nr, nc, step + 1)

            if self._solve_recursive(n, (nr, nc), step + 1, total_squares, visited, path, start_square, step_callback):
                return True

            # Backtrack
            visited[nr][nc] = False
            path.pop()

            if self.timed_out or self.node_limit_reached:
                return False

        return False

    def _solve_iterative(
        self,
        n: int,
        start: Tuple[int, int],
        total_squares: int,
        path: List[Tuple[int, int]],
        step_callback: Optional[Callable[[int, int, int], None]],
    ) -> bool:
        """Explicit stack-based DFS solver to bypass recursion limits."""
        visited = [[False] * n for _ in range(n)]
        visited[start[0]][start[1]] = True
        path.append(start)

        # Stack holds tuples: (current_square, step_number, candidate_moves_iterator_or_list, move_index)
        initial_moves = self._get_ordered_moves(start[0], start[1], n, visited, 1, start)
        stack = [(start, 1, initial_moves, 0)]

        if step_callback:
            step_callback(start[0], start[1], 1)

        while stack:
            if len(path) > len(self.best_path):
                self.best_path = list(path)

            curr, step, moves, idx = stack[-1]

            if step == total_squares:
                if self.closed:
                    if is_knight_move(curr[0], curr[1], start[0], start[1]):
                        return True
                else:
                    return True

            if self._check_limits():
                return False

            if idx < len(moves):
                # Try next move
                nr, nc = moves[idx]
                # Update current frame index for next backtrack
                stack[-1] = (curr, step, moves, idx + 1)

                if not visited[nr][nc]:
                    visited[nr][nc] = True
                    path.append((nr, nc))
                    if step_callback:
                        step_callback(nr, nc, step + 1)

                    next_moves = self._get_ordered_moves(nr, nc, n, visited, step + 1, start)
                    stack.append(((nr, nc), step + 1, next_moves, 0))
            else:
                # Backtrack
                stack.pop()
                last_r, last_c = path.pop()
                visited[last_r][last_c] = False

        return False


def solve(
    n: int,
    start: Tuple[int, int] = (0, 0),
    mode: str = "warnsdorff",
    tie_breaker: str = "distance_from_center",
    timeout: float = 10.0,
    max_nodes: int = 1_000_000,
    closed: bool = False,
    iterative: bool = False,
    step_callback: Optional[Callable[[int, int, int], None]] = None,
) -> Result:
    """Convenience functional interface for solving the Knight's Tour."""
    solver = BacktrackingSolver(
        mode=mode,
        tie_breaker=tie_breaker,
        timeout=timeout,
        max_nodes=max_nodes,
        closed=closed,
    )
    return solver.solve(n=n, start=start, iterative=iterative, step_callback=step_callback)
