"""Local Search strategies for Memetic Algorithm (MA).

Owned by Member 3 (MA Lead).
Provides heuristic repair and hill climbing to refine individual candidate tours.
"""

from typing import List, Tuple
from src.board import KNIGHT_MOVES, is_valid_position


def warnsdorff_degree(r: int, c: int, n: int, visited: set) -> int:
    """Calculate unvisited legal moves from (r, c)."""
    deg = 0
    for dr, dc in KNIGHT_MOVES:
        nr, nc = r + dr, c + dc
        if 0 <= nr < n and 0 <= nc < n and (nr, nc) not in visited:
            deg += 1
    return deg


def repair_chromosome(
    chromosome: List[int],
    n: int,
    start: Tuple[int, int],
    budget: int = 15,
) -> List[int]:
    """Repair dead ends using Warnsdorff-guided greedy extension.

    At the point where the chromosome sequence hits an obstacle or duplicate,
    dynamically replaces the gene with a valid move that minimizes onward degree.
    """
    repaired = list(chromosome)
    visited = {start}
    curr_r, curr_c = start
    repairs_done = 0

    for step_idx in range(len(repaired)):
        move_idx = repaired[step_idx]
        dr, dc = KNIGHT_MOVES[move_idx]
        nr, nc = curr_r + dr, curr_c + dc

        # Check if current gene produces a valid unvisited step
        if is_valid_position(nr, nc, n) and (nr, nc) not in visited:
            visited.add((nr, nc))
            curr_r, curr_c = nr, nc
        else:
            # Need repair if within budget
            if repairs_done >= budget:
                break

            # Find valid onward moves from curr_r, curr_c
            candidates = []
            for m_idx, (mdr, mdc) in enumerate(KNIGHT_MOVES):
                next_r, next_c = curr_r + mdr, curr_c + mdc
                if is_valid_position(next_r, next_c, n) and (next_r, next_c) not in visited:
                    deg = warnsdorff_degree(next_r, next_c, n, visited)
                    candidates.append((deg, m_idx, next_r, next_c))

            if not candidates:
                # No possible escape from this square
                break

            # Pick move with minimum Warnsdorff degree
            candidates.sort(key=lambda x: x[0])
            _, best_move_idx, chosen_r, chosen_c = candidates[0]

            repaired[step_idx] = best_move_idx
            visited.add((chosen_r, chosen_c))
            curr_r, curr_c = chosen_r, chosen_c
            repairs_done += 1

    return repaired
