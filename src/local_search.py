"""Local Search strategies for Memetic Algorithm.

Assigned to: Member 3 (MA Lead)
"""

import random
from typing import List, Tuple
from src.ga import KNIGHT_MOVES


def _decode_path(
    chromosome: List[int],
    n: int,
    start: Tuple[int, int],
    skip_invalid: bool = True,
) -> Tuple[List[Tuple[int, int]], int]:
    """Decode a chromosome into a path and return (path, first_invalid_index)."""
    r, c = start
    path = [(r, c)]
    visited = {(r, c)}
    first_invalid_idx = -1

    for idx, gene in enumerate(chromosome):
        dr, dc = KNIGHT_MOVES[gene]
        nr, nc = r + dr, c + dc
        out_of_board = not (0 <= nr < n and 0 <= nc < n)

        if out_of_board or (nr, nc) in visited:
            if first_invalid_idx == -1:
                first_invalid_idx = idx
            if skip_invalid:
                continue
            break

        r, c = nr, nc
        path.append((r, c))
        visited.add((r, c))

    return path, first_invalid_idx


def _evaluate_fitness(
    chromosome: List[int],
    n: int,
    start: Tuple[int, int],
    skip_invalid: bool = True,
) -> int:
    """Return number of valid moves (same fitness definition as GA)."""
    path, _ = _decode_path(chromosome, n, start, skip_invalid=skip_invalid)
    return len(path) - 1


def _warnsdorff_degree(r: int, c: int, n: int, visited: set) -> int:
    """Count onward unvisited legal knight moves from square (r, c)."""
    count = 0
    for dr, dc in KNIGHT_MOVES:
        nr, nc = r + dr, c + dc
        if 0 <= nr < n and 0 <= nc < n and (nr, nc) not in visited:
            count += 1
    return count


def repair_chromosome(
    chromosome: List[int],
    n: int,
    start: Tuple[int, int],
    budget: int = 15,
    skip_invalid: bool = True,
) -> List[int]:
    """Repair invalid moves in a chromosome using Warnsdorff's heuristic."""
    if n <= 1 or budget <= 0 or not chromosome:
        return chromosome[:]

    repaired = chromosome[:]
    r, c = start
    visited = {(r, c)}
    steps_used = 0

    for idx, gene in enumerate(repaired):
        dr, dc = KNIGHT_MOVES[gene]
        nr, nc = r + dr, c + dc

        if 0 <= nr < n and 0 <= nc < n and (nr, nc) not in visited:
            r, c = nr, nc
            visited.add((r, c))
            continue

        if steps_used >= budget:
            if skip_invalid:
                continue
            break

        # Find all legal unvisited moves from current (r, c)
        candidates = []
        for g_idx, (mdr, mdc) in enumerate(KNIGHT_MOVES):
            mnr, mnc = r + mdr, c + mdc
            if 0 <= mnr < n and 0 <= mnc < n and (mnr, mnc) not in visited:
                deg = _warnsdorff_degree(mnr, mnc, n, visited)
                candidates.append((deg, g_idx, mnr, mnc))

        if not candidates:
            break  # Dead end: no valid moves left from (r, c)

        min_deg = min(item[0] for item in candidates)
        best_choices = [item for item in candidates if item[0] == min_deg]
        _, best_gene, next_r, next_c = random.choice(best_choices)

        repaired[idx] = best_gene
        r, c = next_r, next_c
        visited.add((r, c))
        steps_used += 1

    # Safety guard: never return a chromosome worse than the original
    if _evaluate_fitness(repaired, n, start, skip_invalid) >= _evaluate_fitness(chromosome, n, start, skip_invalid):
        return repaired
    return chromosome[:]


def hill_climb(
    chromosome: List[int],
    n: int,
    start: Tuple[int, int],
    budget: int = 15,
    skip_invalid: bool = True,
) -> List[int]:
    """Stochastic hill climbing: try small gene tweaks and keep strict improvements."""
    if n <= 1 or budget <= 0 or not chromosome:
        return chromosome[:]

    best = chromosome[:]
    best_path, first_bad = _decode_path(best, n, start, skip_invalid=skip_invalid)
    best_fit = len(best_path) - 1
    target = n * n - 1

    if best_fit == target:
        return best

    for _ in range(budget):
        candidate = best[:]

        # Half the time target around the first invalid gene; half the time pick randomly
        if first_bad != -1 and random.random() < 0.5:
            idx = first_bad
        else:
            idx = random.randrange(len(candidate))

        old_gene = candidate[idx]
        new_gene = random.randrange(8)
        if new_gene == old_gene:
            new_gene = (old_gene + 1) % 8
        candidate[idx] = new_gene

        cand_path, cand_bad = _decode_path(candidate, n, start, skip_invalid=skip_invalid)
        cand_fit = len(cand_path) - 1

        if cand_fit > best_fit:
            best = candidate
            best_fit = cand_fit
            first_bad = cand_bad
            if best_fit == target:
                break

    return best


def apply_local_search(
    chromosome: List[int],
    n: int,
    start: Tuple[int, int],
    strategy: str = "repair",
    budget: int = 15,
    skip_invalid: bool = True,
) -> List[int]:
    """Dispatch the chosen local search strategy ('repair', 'hill_climbing', or 'both')."""
    strat = strategy.lower()
    if strat == "repair":
        return repair_chromosome(chromosome, n, start, budget=budget, skip_invalid=skip_invalid)
    if strat in ("hill_climbing", "hill_climb"):
        return hill_climb(chromosome, n, start, budget=budget, skip_invalid=skip_invalid)
    if strat == "both":
        half_budget = max(1, budget // 2)
        improved = repair_chromosome(chromosome, n, start, budget=half_budget, skip_invalid=skip_invalid)
        return hill_climb(improved, n, start, budget=budget - half_budget, skip_invalid=skip_invalid)
    raise ValueError(f"Unknown local search strategy: {strategy}")

