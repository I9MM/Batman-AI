"""Genetic Algorithm (GA) solver for the Knight's Tour problem.

Assigned to: Member 2 (GA Lead)
"""

import random
import time
from typing import Callable, List, Optional, Tuple
from src.board import check_tour_feasibility
from src.result import Result

KNIGHT_MOVES = [
    (2, 1), (1, 2), (-1, 2), (-2, 1),
    (-2, -1), (-1, -2), (1, -2), (2, -1),
]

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
        if population_size < 2:
            raise ValueError(f"population_size must be at least 2, got {population_size}")
        if selection not in ("tournament", "top_pool"):
            raise ValueError(f"Unknown GA selection: {selection!r} (use 'tournament' or 'top_pool')")
        if crossover_type not in ("one_point", "two_point"):
            raise ValueError(f"Unknown crossover_type: {crossover_type!r}")
        self.population_size = population_size
        self.generations = generations
        self.crossover_rate = crossover_rate
        self.mutation_rate = mutation_rate
        self.tournament_size = max(1, min(tournament_size, population_size))
        self.elitism_count = max(0, min(elitism_count, population_size))
        self.skip_invalid = skip_invalid
        self.selection = selection
        self.crossover_type = crossover_type
        self.should_stop = should_stop

    def _random_chromosome(self, n: int) -> Chromosome:
        """One random individual: n*n - 1 random moves."""
        return [random.randrange(8) for _ in range(n * n - 1)]

    def _decode(self, chrom: Chromosome, n: int, start: Tuple[int, int]) -> List[Tuple[int, int]]:
        """Follow the genes on the board; stop at the first invalid move."""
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
            picks = random.sample(range(len(ranked)), self.tournament_size)
            return ranked[min(picks)]
        pool_size = max(2, int(0.3 * len(ranked)))
        return random.choice(ranked[:pool_size])

    def _crossover(self, p1: Chromosome, p2: Chromosome) -> Chromosome:
        """Single-point or two-point crossover (set by crossover_type)."""
        if self.crossover_type == "two_point":
            if len(p1) < 3:
                return p1[:]
            a, b = sorted(random.sample(range(1, len(p1)), 2))
            return p1[:a] + p2[a:b] + p1[b:]

        if len(p1) < 2:
            return p1[:]
        a = random.randrange(1, len(p1))
        return p1[:a] + p2[a:]

    def _mutate(self, chrom: Chromosome) -> Chromosome:
        child = chrom[:]
        if child:
            idx = random.randrange(len(child))
            child[idx] = random.randrange(8)
        return child

    def solve(self, n: int, start: Tuple[int, int] = (0, 0)) -> Result:
        feasible, reason = check_tour_feasibility(n, start=start, closed=False)
        if not feasible:
            return Result(
                path=[],
                success=False,
                time_taken=0.0,
                iterations=0,
                algorithm="Genetic Algorithm (GA)",
                board_size=n,
                start_square=start,
                message=reason,
            )

        t0 = time.perf_counter()
        target = n * n - 1

        population = [self._random_chromosome(n) for _ in range(self.population_size)]
        generations_run = 0
        fitness_history = []

        for gen in range(self.generations):
            generations_run = gen + 1
            population.sort(key=lambda ch: self._fitness(ch, n, start), reverse=True)
            best_fit = self._fitness(population[0], n, start)
            fitness_history.append(best_fit)
            if best_fit == target:
                break
            if self.should_stop is not None and self.should_stop():
                break
            new_pop = [ch[:] for ch in population[:self.elitism_count]]
            while len(new_pop) < self.population_size:
                p1 = self._select_parent(population)
                p2 = self._select_parent(population)
                if random.random() < self.crossover_rate:
                    child = self._crossover(p1, p2)
                else:
                    child = p1[:]
                if random.random() < self.mutation_rate:
                    child = self._mutate(child)
                new_pop.append(child)
            population = new_pop

        population.sort(key=lambda ch: self._fitness(ch, n, start), reverse=True)
        final_fit = self._fitness(population[0], n, start)
        if fitness_history and final_fit > fitness_history[-1]:
            fitness_history[-1] = final_fit

        best_path = self._decode(population[0], n, start)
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


def solve(n: int, start: Tuple[int, int] = (0, 0), **kwargs) -> Result:
    solver = GeneticAlgorithmSolver(**kwargs)
    return solver.solve(n=n, start=start)