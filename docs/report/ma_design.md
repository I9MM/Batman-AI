# Memetic Algorithm and Local Search: Design & Specification

**Author:** Member 3 — Duaa Amer (MA Lead)  
**Module:** `src/ma.py`, `src/local_search.py`

---

## 1. Algorithmic Overview

The Memetic Algorithm (MA) is a hybrid evolutionary solver that combines global population-based exploration (from `src/ga.py`) with individual local learning (in `src/local_search.py`):
$$\text{MA} = \text{Genetic Algorithm (Global Search)} + \text{Local Search (Individual Refinement)}$$

1. **Chromosome Encoding:** Each individual is a vector of move indices matching `src/ga.py`'s `KNIGHT_MOVES` table:
   $$C = (g_1, g_2, \dots, g_{n^2 - 1}), \quad g_i \in \{0, 1, \dots, 7\}$$
2. **Fitness Function:** The fitness of a chromosome $C$ is the number of valid knight moves executed from `start`:
   $$f(C) = |\text{Decode}(C)| - 1, \quad f_{\max} = n^2 - 1$$
3. **Hybrid Evolution Loop:** After tournament/top-pool selection, crossover, and mutation generate a new `child`, local search refines `child` before it enters the next generation.

---

## 2. Local Search Strategies & Design Choices

### Strategy (a): Warnsdorff-Guided Repair (`repair_chromosome`)
1. Walk along the knight's path defined by $C$. Valid moves are accepted into `visited`.
2. When an invalid move is encountered (out of bounds or already visited), and `steps_used < budget`, inspect all legal unvisited neighbors $(mnr, mnc)$ from the current square $(r, c)$.
3. Compute each candidate's onward degree $\deg(mnr, mnc)$ (number of unvisited legal moves from that square) and pick a move minimizing $\deg(mnr, mnc)$.
4. **Tie-Breaking Choice:** Ties among minimum-degree candidates are broken **randomly** rather than deterministically, preserving population diversity across individuals while still guiding the knight away from dead ends.
5. **Monotonicity Safety Guard:** Because `skip_invalid=True` allows later genes to still execute after a skipped gene, fixing an early gene can shift the trajectory. A final fitness check ensures the repaired chromosome is only kept if $f(C_{\text{repaired}}) \ge f(C)$.

### Strategy (b): Stochastic Hill Climbing (`hill_climb`)
- Runs for up to `budget` iterations per offspring.
- In each step, perturbs one gene (50% probability targeting the first invalid move index `first_bad`, 50% random index) to a distinct move in $\{0,\dots,7\}$.
- Accepts the candidate strictly if $f(C') > f(C)$, stopping early if $f_{\max} = n^2 - 1$ is reached.

### Local Search Budget (`local_search_budget`)
- Unbounded repair on every offspring in every generation would turn the algorithm into repeated full Warnsdorff searches, increasing runtime and collapsing genetic diversity into identical clones.
- Bounding local improvements to `budget` steps per individual (default `15` in `local_search.py`, `20` in `ma.py`) balances **exploration** (GA crossover/mutation) with **exploitation** (local refinement).

### Learning Modes: Lamarckian vs. Baldwinian
- **Lamarckian (Default):** Improved genes produced by local search are written directly back into the chromosome so offspring inherit the repaired path segments.
- **Baldwinian (Optional):** Local search evaluates the individual's potential fitness (`learned_fit`) for selection ranking, while the original un-repaired genome is preserved in the population.

---

## 3. Safeguards, Optimisations & Complexity

Let $P$ = `population_size`, $L = n^2 - 1$ = chromosome length, and $B$ = `local_search_budget`.

| Solver | Per-Generation Time | Space Complexity | Empirical Result ($n=8$, start $(0,0)$) |
| :--- | :--- | :--- | :--- |
| **Pure GA** | $O(P \log P \cdot n^2)$ (re-evaluates in sort) | $O(P \cdot n^2)$ | `41/64` (`64.1%`), 500 gens, `1.4295s` (Failed) |
| **MA (Repair)** | $O(P \cdot (n^2 + B) + P \log P)$ | $O(P \cdot n^2)$ | `64/64` (`100.0%`), 4 gens, `0.0699s` (Success) |
| **MA (Hill Climb)** | $O(P \cdot B \cdot n^2 + P \log P)$ | $O(P \cdot n^2)$ | Higher per-step decode cost; slower than Repair |

*(Note: Although MA has a higher computational cost **per generation** than GA due to local search, it eliminates fitness plateaus and converges in far fewer generations via early stopping, yielding significantly lower total runtime.)*

### Implemented Safeguards & Optimisations
- **Mathematical Pre-Screening:** Calls `is_valid_position` and `check_tour_feasibility` before evolution to immediately reject impossible sizes ($n \in \{2, 3, 4\}$) or invalid $5 \times 5$ parity starts.
- **Fitness Caching:** Stores `(chromosome, fitness)` pairs (`scored_pop`) so sorting does not re-decode chromosomes repeatedly.
- **Early Stopping:** Terminates immediately once $f(C) = n^2 - 1$ is achieved.
- **Parameter Guards:** Clamps `tournament_size` and `elitism_count` to `population_size` to avoid sampling errors on small test configurations.