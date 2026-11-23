"""Genetic Algorithm (GA) solver for the Knight's Tour problem.

Owned by Member 2 (GA Lead).
Encodes candidate tours as sequences of move indices (0..7) from the start square.
Fitness evaluates the number of consecutive valid, non-revisited moves.
"""

import random
import time
from typing import List, Tuple, Optional, Callable
from src.board import KNIGHT_MOVES, is_valid_position, check_tour_feasibility
from src.result import Result


class GeneticAlgorithmSolver:
    """Solves or approximates the Knight's Tour using evolutionary search."""

    def __init__(
        self,
        population_size: int = 150,
        generations: int = 1000,
        crossover_rate: float = 0.85,
        mutation_rate: float = 0.08,
        tournament_size: int = 5,
        elitism_count: int = 2,
        stagnation_limit: int = 200,
    ) -> None:
        self.population_size = population_size
        self.generations = generations
        self.crossover_rate = crossover_rate
        self.mutation_rate = mutation_rate
        self.tournament_size = tournament_size
        self.elitism_count = elitism_count
        self.stagnation_limit = stagnation_limit

    def _decode_chromosome(
        self, chromosome: List[int], n: int, start: Tuple[int, int]
    ) -> Tuple[List[Tuple[int, int]], int]:
        """Simulate tour execution following chromosome move indices.

        Returns:
            (path, fitness): Visited coordinates and count of valid consecutive steps.
        """
        path = [start]
        visited = {start}
        curr_r, curr_c = start

        for move_idx in chromosome:
            dr, dc = KNIGHT_MOVES[move_idx]
            nr, nc = curr_r + dr, curr_c + dc

            if not is_valid_position(nr, nc, n) or (nr, nc) in visited:
                break  # Dead end or collision reached

            visited.add((nr, nc))
            path.append((nr, nc))
            curr_r, curr_c = nr, nc

        # Fitness is total squares visited (max n*n)
        fitness = len(path)
        return path, fitness

    def _tournament_select(self, population: List[List[int]], fitnesses: List[int]) -> List[int]:
        """Tournament selection."""
        candidates = random.sample(range(len(population)), self.tournament_size)
        best_idx = max(candidates, key=lambda idx: fitnesses[idx])
        return list(population[best_idx])

    def _crossover(self, parent1: List[int], parent2: List[int]) -> Tuple[List[int], List[int]]:
        """Single-point crossover between two chromosomes."""
        if random.random() > self.crossover_rate or len(parent1) < 2:
            return list(parent1), list(parent2)

        point = random.randint(1, len(parent1) - 1)
        child1 = parent1[:point] + parent2[point:]
        child2 = parent2[:point] + parent1[point:]
        return child1, child2

    def _mutate(self, chromosome: List[int]) -> None:
        """Random reset mutation on individual genes."""
        for i in range(len(chromosome)):
            if random.random() < self.mutation_rate:
                chromosome[i] = random.randint(0, 7)

    def solve(
        self,
        n: int,
        start: Tuple[int, int] = (0, 0),
        step_callback: Optional[Callable[[int, int, int], None]] = None,
    ) -> Result:
        """Run Genetic Algorithm search for Knight's Tour."""
        feasible, reason = check_tour_feasibility(n, start=start)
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

        if n == 1:
            return Result(
                path=[start],
                success=True,
                time_taken=0.0,
                iterations=1,
                algorithm="Genetic Algorithm (GA)",
                board_size=1,
                start_square=start,
                message="Trivial 1x1 tour found.",
            )

        start_time = time.perf_counter()
        chromosome_len = n * n - 1
        target_fitness = n * n

        # Initialize random population
        population = [
            [random.randint(0, 7) for _ in range(chromosome_len)]
            for _ in range(self.population_size)
        ]

        best_path: List[Tuple[int, int]] = []
        best_fitness = 0
        fitness_history: List[float] = []
        stagnation_counter = 0

        for gen in range(1, self.generations + 1):
            # Evaluate fitness
            evaluations = [self._decode_chromosome(ind, n, start) for ind in population]
            fitnesses = [fit for _, fit in evaluations]

            # Track generation metrics
            gen_best_idx = int(max(range(len(fitnesses)), key=lambda i: fitnesses[i]))
            gen_best_fit = fitnesses[gen_best_idx]
            fitness_history.append(float(gen_best_fit))

            if gen_best_fit > best_fitness:
                best_fitness = gen_best_fit
                best_path = evaluations[gen_best_idx][0]
                stagnation_counter = 0
            else:
                stagnation_counter += 1

            if best_fitness == target_fitness:
                elapsed = time.perf_counter() - start_time
                return Result(
                    path=best_path,
                    success=True,
                    time_taken=elapsed,
                    iterations=gen,
                    fitness_history=fitness_history,
                    algorithm="Genetic Algorithm (GA)",
                    board_size=n,
                    start_square=start,
                    message=f"Full tour discovered in generation {gen}.",
                )

            if stagnation_counter >= self.stagnation_limit:
                break

            # Elitism: retain top individuals
            sorted_indices = sorted(range(len(fitnesses)), key=lambda i: fitnesses[i], reverse=True)
            next_pop = [list(population[i]) for i in sorted_indices[: self.elitism_count]]

            # Reproduction
            while len(next_pop) < self.population_size:
                p1 = self._tournament_select(population, fitnesses)
                p2 = self._tournament_select(population, fitnesses)
                c1, c2 = self._crossover(p1, p2)
                self._mutate(c1)
                self._mutate(c2)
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
            algorithm="Genetic Algorithm (GA)",
            board_size=n,
            start_square=start,
            message=msg,
        )


def solve(n: int, start: Tuple[int, int] = (0, 0), **kwargs) -> Result:
    """Functional interface for GA solver."""
    solver = GeneticAlgorithmSolver(**kwargs)
    return solver.solve(n=n, start=start)
