"""Memetic Algorithm (MA) solver for the Knight's Tour problem.

Owned by Member 3 (MA Lead).
Combines population-based evolutionary search (GA) with individual learning /
heuristic local search (Warnsdorff repair) applied to offspring.
"""

import random
import time
from typing import List, Tuple, Optional, Callable
from src.board import KNIGHT_MOVES, is_valid_position, check_tour_feasibility
from src.result import Result
from src.local_search import repair_chromosome


class MemeticAlgorithmSolver:
    """Hybrid evolutionary algorithm combining GA exploration with local heuristic refinement."""

    def __init__(
        self,
        population_size: int = 100,
        generations: int = 500,
        crossover_rate: float = 0.85,
        mutation_rate: float = 0.05,
        tournament_size: int = 5,
        elitism_count: int = 2,
        local_search_budget: int = 20,
        local_search_rate: float = 0.5,
    ) -> None:
        self.population_size = population_size
        self.generations = generations
        self.crossover_rate = crossover_rate
        self.mutation_rate = mutation_rate
        self.tournament_size = tournament_size
        self.elitism_count = elitism_count
        self.local_search_budget = local_search_budget
        self.local_search_rate = local_search_rate

    def _decode_chromosome(
        self, chromosome: List[int], n: int, start: Tuple[int, int]
    ) -> Tuple[List[Tuple[int, int]], int]:
        """Decode chromosome into path coordinates and count valid consecutive squares."""
        path = [start]
        visited = {start}
        curr_r, curr_c = start

        for move_idx in chromosome:
            dr, dc = KNIGHT_MOVES[move_idx]
            nr, nc = curr_r + dr, curr_c + dc

            if not is_valid_position(nr, nc, n) or (nr, nc) in visited:
                break

            visited.add((nr, nc))
            path.append((nr, nc))
            curr_r, curr_c = nr, nc

        return path, len(path)

    def _tournament_select(self, population: List[List[int]], fitnesses: List[int]) -> List[int]:
        candidates = random.sample(range(len(population)), self.tournament_size)
        best_idx = max(candidates, key=lambda idx: fitnesses[idx])
        return list(population[best_idx])

    def _crossover(self, p1: List[int], p2: List[int]) -> Tuple[List[int], List[int]]:
        if random.random() > self.crossover_rate or len(p1) < 2:
            return list(p1), list(p2)
        pt = random.randint(1, len(p1) - 1)
        return p1[:pt] + p2[pt:], p2[:pt] + p1[pt:]

    def _mutate(self, chromosome: List[int]) -> None:
        for i in range(len(chromosome)):
            if random.random() < self.mutation_rate:
                chromosome[i] = random.randint(0, 7)

    def solve(
        self,
        n: int,
        start: Tuple[int, int] = (0, 0),
        step_callback: Optional[Callable[[int, int, int], None]] = None,
    ) -> Result:
        """Execute Memetic Algorithm search."""
        feasible, reason = check_tour_feasibility(n, start=start)
        if not feasible:
            return Result(
                path=[],
                success=False,
                time_taken=0.0,
                iterations=0,
                algorithm="Memetic Algorithm (MA)",
                board_size=n,
                start_square=start,
                message=reason,
            )

        if n == 1:
            return Result(
                path=[start],
                success=True,
                time_taken=0.0,
                iterations=1,
                algorithm="Memetic Algorithm (MA)",
                board_size=1,
                start_square=start,
                message="Trivial 1x1 tour found.",
            )

        start_time = time.perf_counter()
        chromosome_len = n * n - 1
        target_fitness = n * n

        population = [
            [random.randint(0, 7) for _ in range(chromosome_len)]
            for _ in range(self.population_size)
        ]

        # Initial repair pass
        for i in range(len(population)):
            if random.random() < self.local_search_rate:
                population[i] = repair_chromosome(population[i], n, start, budget=self.local_search_budget)

        best_path: List[Tuple[int, int]] = []
        best_fitness = 0
        fitness_history: List[float] = []

        for gen in range(1, self.generations + 1):
            evaluations = [self._decode_chromosome(ind, n, start) for ind in population]
            fitnesses = [fit for _, fit in evaluations]

            gen_best_idx = int(max(range(len(fitnesses)), key=lambda i: fitnesses[i]))
            gen_best_fit = fitnesses[gen_best_idx]
            fitness_history.append(float(gen_best_fit))

            if gen_best_fit > best_fitness:
                best_fitness = gen_best_fit
                best_path = evaluations[gen_best_idx][0]

            if best_fitness == target_fitness:
                elapsed = time.perf_counter() - start_time
                return Result(
                    path=best_path,
                    success=True,
                    time_taken=elapsed,
                    iterations=gen,
                    fitness_history=fitness_history,
                    algorithm="Memetic Algorithm (MA)",
                    board_size=n,
                    start_square=start,
                    message=f"Full tour discovered in generation {gen}.",
                )

            sorted_indices = sorted(range(len(fitnesses)), key=lambda i: fitnesses[i], reverse=True)
            next_pop = [list(population[i]) for i in sorted_indices[: self.elitism_count]]

            while len(next_pop) < self.population_size:
                p1 = self._tournament_select(population, fitnesses)
                p2 = self._tournament_select(population, fitnesses)
                c1, c2 = self._crossover(p1, p2)
                self._mutate(c1)
                self._mutate(c2)

                # Local search / repair on offspring (individual learning)
                if random.random() < self.local_search_rate:
                    c1 = repair_chromosome(c1, n, start, budget=self.local_search_budget)
                if random.random() < self.local_search_rate:
                    c2 = repair_chromosome(c2, n, start, budget=self.local_search_budget)

                next_pop.append(c1)
                if len(next_pop) < self.population_size:
                    next_pop.append(c2)

            population = next_pop

        elapsed = time.perf_counter() - start_time
        success = (best_fitness == target_fitness)
        msg = "Full tour found." if success else f"Partial tour found: {best_fitness}/{target_fitness} squares."

        return Result(
            path=best_path,
            success=success,
            time_taken=elapsed,
            iterations=len(fitness_history),
            fitness_history=fitness_history,
            algorithm="Memetic Algorithm (MA)",
            board_size=n,
            start_square=start,
            message=msg,
        )


def solve(n: int, start: Tuple[int, int] = (0, 0), **kwargs) -> Result:
    """Functional interface for MA solver."""
    solver = MemeticAlgorithmSolver(**kwargs)
    return solver.solve(n=n, start=start)
