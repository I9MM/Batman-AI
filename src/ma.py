"""Memetic Algorithm (MA) solver for the Knight's Tour problem.

Assigned to: Member 3 (MA Lead)
"""

import random
import time
from typing import Callable, List, Optional, Tuple
from src.board import check_tour_feasibility, is_valid_position
from src.ga import GeneticAlgorithmSolver
from src.local_search import apply_local_search
from src.result import Result


class MemeticAlgorithmSolver:
    """Hybrid evolutionary algorithm combining GA with local heuristic search."""

    def __init__(
        self,
        population_size: int = 100,
        generations: int = 500,
        crossover_rate: float = 0.8,
        mutation_rate: float = 0.05,
        tournament_size: int = 5,
        elitism_count: int = 2,
        local_search_budget: int = 20,
        skip_invalid: bool = True,
        selection: str = "tournament",
        crossover_type: str = "two_point",
        local_search_strategy: str = "repair",
        learning_mode: str = "lamarckian",
        should_stop: Optional[Callable[[], bool]] = None,
    ) -> None:
        self.population_size = population_size
        self.generations = generations
        self.crossover_rate = crossover_rate
        self.mutation_rate = mutation_rate
        if population_size < 2:
            raise ValueError(f"population_size must be at least 2, got {population_size}")
        self.tournament_size = max(1, min(tournament_size, population_size))
        self.elitism_count = max(0, min(elitism_count, population_size))
        self.local_search_budget = local_search_budget
        self.skip_invalid = skip_invalid
        self.selection = selection.lower()
        self.local_search_strategy = local_search_strategy.lower()
        self.learning_mode = learning_mode.lower()
        self.should_stop = should_stop

        if self.selection not in ("tournament", "top_pool", "roulette"):
            raise ValueError(f"Unknown MA selection: {selection!r}")
        if self.learning_mode not in ("lamarckian", "baldwinian"):
            raise ValueError(f"Unknown learning_mode: {learning_mode}")

        self.ga = GeneticAlgorithmSolver(
            population_size=self.population_size,
            generations=self.generations,
            crossover_rate=self.crossover_rate,
            mutation_rate=self.mutation_rate,
            tournament_size=self.tournament_size,
            elitism_count=self.elitism_count,
            skip_invalid=self.skip_invalid,
            selection="tournament" if self.selection == "roulette" else self.selection,
            crossover_type=crossover_type,
        )

    def _select_parent(
        self,
        scored_pop: List[Tuple[List[int], int]],
        ranked_chroms: List[List[int]],
    ) -> List[int]:
        """Select one parent using roulette wheel or delegate to GA's selector."""
        if self.selection == "roulette":
            weights = [max(0, fit) + 1 for _, fit in scored_pop]
            return random.choices(ranked_chroms, weights=weights, k=1)[0]
        return self.ga._select_parent(ranked_chroms)

    def solve(self, n: int, start: Tuple[int, int] = (0, 0)) -> Result:
        if not is_valid_position(start[0], start[1], n):
            return Result(
                path=[],
                success=False,
                time_taken=0.0,
                iterations=0,
                algorithm="Memetic Algorithm (MA)",
                board_size=n,
                start_square=start,
                message=f"Start square {start} is out of bounds for {n}x{n} board.",
            )

        feasible, reason = check_tour_feasibility(n, start=start, closed=False)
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
                fitness_history=[0],
                algorithm="Memetic Algorithm (MA)",
                board_size=1,
                start_square=start,
                message="Trivial 1x1 tour found.",
            )

        t0 = time.perf_counter()
        target = n * n - 1

        population = [self.ga._random_chromosome(n) for _ in range(self.population_size)]
        scored_pop: List[Tuple[List[int], int]] = [
            (ch, self.ga._fitness(ch, n, start)) for ch in population
        ]

        best_chrom_overall, best_fit_overall = max(scored_pop, key=lambda item: item[1])
        best_chrom_overall = best_chrom_overall[:]

        generations_run = 0
        fitness_history: List[float] = []

        for gen in range(self.generations):
            generations_run = gen + 1
            scored_pop.sort(key=lambda item: item[1], reverse=True)
            best_fit = scored_pop[0][1]
            fitness_history.append(best_fit)

            if best_fit == target:
                break
            if self.should_stop is not None and self.should_stop():
                break

            ranked_chroms = [ch for ch, _ in scored_pop]
            new_scored_pop: List[Tuple[List[int], int]] = [
                (ch[:], fit) for ch, fit in scored_pop[: self.elitism_count]
            ]

            found_solution = False
            while len(new_scored_pop) < self.population_size:
                p1 = self._select_parent(scored_pop, ranked_chroms)
                p2 = self._select_parent(scored_pop, ranked_chroms)

                if random.random() < self.crossover_rate:
                    child = self.ga._crossover(p1, p2)
                else:
                    child = p1[:]

                if random.random() < self.mutation_rate:
                    child = self.ga._mutate(child)

                improved_child = apply_local_search(
                    child,
                    n,
                    start,
                    strategy=self.local_search_strategy,
                    budget=self.local_search_budget,
                    skip_invalid=self.skip_invalid,
                )
                learned_fit = self.ga._fitness(improved_child, n, start)

                if learned_fit > best_fit_overall:
                    best_fit_overall = learned_fit
                    best_chrom_overall = improved_child[:]

                if self.learning_mode == "lamarckian":
                    new_scored_pop.append((improved_child, learned_fit))
                else:
                    new_scored_pop.append((child, learned_fit))

                if learned_fit == target:
                    found_solution = True
                    break

            scored_pop = new_scored_pop
            if found_solution:
                break

        if best_fit_overall > (fitness_history[-1] if fitness_history else -1):
            if fitness_history:
                fitness_history[-1] = best_fit_overall
            else:
                fitness_history.append(best_fit_overall)

        best_path = self.ga._decode(best_chrom_overall, n, start)
        success = len(best_path) == n * n

        return Result(
            path=best_path,
            success=success,
            time_taken=time.perf_counter() - t0,
            iterations=generations_run,
            fitness_history=fitness_history,
            algorithm="Memetic Algorithm (MA)",
            board_size=n,
            start_square=start,
            message=(
                "Complete tour found."
                if success
                else f"No complete tour; best partial path visited {len(best_path)}/{n * n} squares."
            ),
        )


def solve(n: int, start: Tuple[int, int] = (0, 0), **kwargs) -> Result:
    solver = MemeticAlgorithmSolver(**kwargs)
    return solver.solve(n=n, start=start)