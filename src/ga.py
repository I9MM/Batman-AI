"""Genetic Algorithm (GA) solver for the Knight's Tour problem.

Assigned to: Member 2 (GA Lead)
"""

import random
import time
from typing import Callable, List, Optional, Tuple

from src.board import KNIGHT_MOVES, check_tour_feasibility, is_valid_position
from src.result import Result

Chromosome = List[int]


class GeneticAlgorithmSolver:
    """Evolutionary search solver for the Knight's Tour."""

    def __init__(
        self,
        population_size: int = 100,
        generations: int = 500,
        crossover_rate: float = 0.8,
        mutation_rate: float = 0.05,
        tournament_size: int = 5,
        elitism_count: int = 2,
        skip_invalid: bool = True,
        selection: str = "tournament",
        crossover_type: str = "two_point",
        should_stop: Optional[Callable[[], bool]] = None,
    ) -> None:
        self.population_size = max(2, population_size)
        self.generations = generations
        self.crossover_rate = crossover_rate
        self.mutation_rate = mutation_rate
        self.tournament_size = max(1, min(tournament_size, self.population_size))
        self.elitism_count = max(0, min(elitism_count, self.population_size - 1))
        self.skip_invalid = skip_invalid
        self.selection = selection.lower()
        self.crossover_type = crossover_type.lower()
        self.should_stop = should_stop

        if self.selection not in ("tournament", "top_pool"):
            raise ValueError(f"Unknown GA selection: {selection!r}")
        if self.crossover_type not in ("one_point", "two_point"):
            raise ValueError(f"Unknown crossover_type: {crossover_type!r}")

    def _random_chromosome(self, n: int) -> Chromosome:
        """One random individual: n*n - 1 random moves."""
        return [random.randrange(8) for _ in range(n * n - 1)]

    def _decode(self, chrom: Chromosome, n: int, start: Tuple[int, int]) -> List[Tuple[int, int]]:
        """Follow the genes on the board.

        Invalid moves (off-board or revisits) are skipped when skip_invalid=True,
        otherwise decoding stops at the first invalid move.
        """
        r, c = start
        path = [(r, c)]
        visited = {(r, c)}
        for gene in chrom:
            dr, dc = KNIGHT_MOVES[gene]
            nr, nc = r + dr, c + dc
            out_of_board = not (0 <= nr < n and 0 <= nc < n)
            if out_of_board or (nr, nc) in visited:
                if self.skip_invalid:
                    continue
                break
            r, c = nr, nc
            path.append((r, c))
            visited.add((r, c))
        return path

    def _fitness(self, chrom: Chromosome, n: int, start: Tuple[int, int]) -> int:
        return len(self._decode(chrom, n, start)) - 1

    def _select_parent(self, ranked: List[Chromosome]) -> Chromosome:
        """Pick one parent. `ranked` is sorted best -> worst."""
        if self.selection == "tournament":
            k = min(self.tournament_size, len(ranked))
            picks = random.sample(range(len(ranked)), k)
            return ranked[min(picks)]
        pool_size = max(2, int(0.3 * len(ranked)))
        return random.choice(ranked[:pool_size])

    def _crossover(self, p1: Chromosome, p2: Chromosome) -> Chromosome:
        """Single-point or two-point crossover (set by crossover_type)."""
        if len(p1) < 3:
            return p1[:]
        if self.crossover_type == "two_point":
            a, b = sorted(random.sample(range(1, len(p1)), 2))
            return p1[:a] + p2[a:b] + p1[b:]
        a = random.randrange(1, len(p1))
        return p1[:a] + p2[a:]

    def _mutate(self, chrom: Chromosome) -> Chromosome:
        """Change one random gene to a different move (no no-op)."""
        child = chrom[:]
        if not child:
            return child
        idx = random.randrange(len(child))
        child[idx] = (child[idx] + random.randrange(1, 8)) % 8
        return child

    def _fail(self, n: int, start: Tuple[int, int], t0: float, msg: str) -> Result:
        return Result(
            path=[],
            success=False,
            time_taken=time.perf_counter() - t0,
            iterations=0,
            fitness_history=[],
            algorithm="Genetic Algorithm (GA)",
            board_size=n,
            start_square=start,
            message=msg,
        )

    def solve(
        self,
        n: int,
        start: Tuple[int, int] = (0, 0),
        should_stop: Optional[Callable[[], bool]] = None,
    ) -> Result:
        t0 = time.perf_counter()
        stop_fn = should_stop if should_stop is not None else self.should_stop

        if n < 1 or not is_valid_position(start[0], start[1], n):
            return self._fail(
                n, start, t0, f"Start square {start} is out of bounds for {n}x{n} board."
            )

        feasible, reason = check_tour_feasibility(n, start=start, closed=False)
        if not feasible:
            return self._fail(n, start, t0, reason)

        if n == 1:
            return Result(
                path=[start],
                success=True,
                time_taken=time.perf_counter() - t0,
                iterations=1,
                fitness_history=[0],
                algorithm="Genetic Algorithm (GA)",
                board_size=1,
                start_square=start,
                message="Trivial 1x1 tour found.",
            )

        target = n * n - 1
        population = [self._random_chromosome(n) for _ in range(self.population_size)]
        generations_run = 0
        fitness_history: List[int] = []
        best_chrom: Chromosome = population[0][:]
        best_overall = -1

        for gen in range(self.generations):
            generations_run = gen + 1

            scored = sorted(
                ((self._fitness(ch, n, start), ch) for ch in population),
                key=lambda x: x[0],
                reverse=True,
            )
            population = [ch for _, ch in scored]
            best_fit = scored[0][0]
            fitness_history.append(best_fit)

            if best_fit > best_overall:
                best_overall = best_fit
                best_chrom = population[0][:]

            if best_fit == target:
                break
            if stop_fn is not None and stop_fn():
                break
            if gen == self.generations - 1:
                break

            new_pop = [ch[:] for ch in population[: self.elitism_count]]
            while len(new_pop) < self.population_size:
                p1 = self._select_parent(population)
                p2 = self._select_parent(population)
                child = (
                    self._crossover(p1, p2)
                    if random.random() < self.crossover_rate
                    else p1[:]
                )
                if random.random() < self.mutation_rate:
                    child = self._mutate(child)
                new_pop.append(child)
            population = new_pop

        best_path = self._decode(best_chrom, n, start)
        success = len(best_path) == n * n

        return Result(
            path=best_path,
            success=success,
            time_taken=time.perf_counter() - t0,
            iterations=generations_run,
            fitness_history=fitness_history,
            algorithm="Genetic Algorithm (GA)",
            board_size=n,
            start_square=start,
            message=(
                "Complete tour found."
                if success
                else f"No complete tour; best partial path visited "
                     f"{len(best_path)}/{n * n} squares."
            ),
        )


def solve(
    n: int,
    start: Tuple[int, int] = (0, 0),
    should_stop: Optional[Callable[[], bool]] = None,
    **kwargs,
) -> Result:
    solver = GeneticAlgorithmSolver(**kwargs)
    return solver.solve(n=n, start=start, should_stop=should_stop)