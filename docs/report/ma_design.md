# Memetic Algorithm and Local Search: Design & Specification

**Author:** Member 3 — Duaa Amer (MA Lead)  
**Modules:** `src/ma.py`, `src/local_search.py`  
**Primary Literature Baseline:** J. Al-Gharaibeh, Z. Qawagneh, and H. Al-Zahawi (2007)

---

## 1. Algorithmic Overview

The Memetic Algorithm (MA) is a hybrid evolutionary solver that combines global population-based search (`src/ga.py`) with individual local refinement (`src/local_search.py`):
$$\text{MA} = \text{Genetic Algorithm (Global Search)} + \text{Local Search (Individual Learning)}$$

1. **Chromosome Encoding:** Each individual is a list of move indices matching `KNIGHT_MOVES` in `src/ga.py` (which follows the exact 8-direction ordering from Al-Gharaibeh et al., 2007):
   $$C = (g_1, g_2, \dots, g_{n^2 - 1}), \quad g_i \in \{0, 1, \dots, 7\}$$
2. **Fitness Function:** The fitness of a chromosome $C$ is the number of valid knight moves executed from `start`:
   $$f(C) = |\text{Decode}(C)| - 1, \quad f_{\max} = n^2 - 1$$
3. **Hybrid Evolution Loop:** After parent selection (`tournament`, `top_pool`, or `roulette` for paper-baseline experiments), crossover (`two_point` or `one_point`), and mutation produce a `child`, local search refines `child` before the next generation is formed.

---

## 2. Local Search Strategies & Design Choices

### Strategy (a): Warnsdorff-Guided Repair (`repair_chromosome`)
1. Walk along the knight's path defined by $C$, recording valid squares in `visited`.
2. When an invalid move occurs (out of bounds or already visited) and `steps_used < budget`, inspect all legal unvisited neighbors $(mnr, mnc)$ from the current square $(r, c)$.
3. Compute each candidate's Warnsdorff onward degree $\deg(mnr, mnc)$ (number of unvisited legal moves from that square) and keep the moves with the smallest degree.
4. **Tie-Breaking Choice (Extension over Baseline):** Ties among minimum-degree moves are broken **randomly** (`random.choice`) instead of picking a fixed index, preserving genetic diversity across the population.
5. **Monotonicity Safety Guard:** Because `ga.py` uses `skip_invalid=True` by default, repairing an early gene can shift later moves. A final guard keeps the repaired chromosome only if $f(C_{\text{repaired}}) \ge f(C)$.

### Strategy (b): Stochastic Hill Climbing (`hill_climb`) & Combined (`both`)
- **`hill_climbing`:** Runs up to `budget` tweaks per offspring. Each step changes one gene (50% targeting the first invalid move `first_bad`, 50% a random index) to a different direction in $\{0,\dots,7\}$, keeping the change only if $f(C') > f(C)$.
- **`both`:** Splits `budget` in half—first applies `repair_chromosome` to fix dead ends, then applies `hill_climb` for fine-tuning.

### Local Search Budget (`local_search_budget`)
- Setting `budget = n * n` (e.g., `64` on $8 \times 8$) matches Al-Gharaibeh et al. (2007)'s unbounded repair pass.
- Setting a bounded `budget` (default `15` in `local_search.py`, `20` in `ma.py`) limits how much work local search does per child, keeping a balance between **exploration** (GA) and **exploitation** (local refinement). On harder interior starting squares (e.g., `(3, 5)` on $8 \times 8$), a small budget like `20` can occasionally stall at `63/64`, whereas raising `budget` to `64` resolves the final dead end cleanly.

### Learning Modes: Lamarckian vs. Baldwinian
- **Lamarckian (Default, matches Al-Gharaibeh et al., 2007):** The repaired genes (`improved_child`) are written directly back into the population so future generations inherit the learned path.
- **Baldwinian (`learning_mode="baldwinian"`):** Selection uses the improved fitness (`learned_fit`), while the original un-repaired `child` stays in the population (used to test whether gene inheritance is necessary for Knight's Tour).

---

## 3. Complexity & Safeguards

Let $P$ = `population_size`, $L = n^2 - 1$ = chromosome length, and $B$ = `local_search_budget`.

| Solver / Mode | Per-Generation Time Complexity | Space Complexity |
| :--- | :--- | :--- |
| **Pure GA (`src/ga.py`)** | $O(P \log P \cdot n^2)$ (re-evaluates inside sort) | $O(P \cdot n^2)$ |
| **MA — Repair** | $O(P \cdot (n^2 + B) + P \log P)$ | $O(P \cdot n^2)$ |
| **MA — Hill Climb** | $O(P \cdot B \cdot n^2 + P \log P)$ | $O(P \cdot n^2)$ |

*(Note: Even though MA costs slightly more **per generation** than GA due to local search, it escapes local optima and finishes in far fewer generations via early stopping, resulting in much lower total runtime.)*

### Implemented Safeguards & Optimisations
- **Mathematical Pre-Screening:** Calls `is_valid_position` and `check_tour_feasibility` upfront to reject out-of-bounds starts, impossible board sizes ($n \in \{2, 3, 4\}$), or invalid $5 \times 5$ parity positions.
- **Fitness Caching (`scored_pop`):** Stores `(chromosome, fitness)` pairs so sorting and `roulette` selection do not re-decode chromosomes.
- **Early Stopping:** Stops immediately once $f(C) = n^2 - 1$ is reached.
- **Parameter Guards:** Clamps `tournament_size` and `elitism_count` to `population_size` to avoid sampling errors on small runs.

---

## 4. Experimental Results & Discussion ($8 \times 8$, Start `(0, 0)`)

| Configuration / Algorithm | Key Parameters | Squares Visited | Valid Tour | Generations | Runtime (s) |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **Pure GA (`src/ga.py`)** | `pop=100`, `gen=500`, `tournament`, `two_point` | 41 / 64 (64.1%) | False | 500 | 1.4295 |
| **MA — Hill Climbing** | `strategy="hill_climbing"`, `budget=20`, `lamarckian` | 47 / 64 (73.4%) | False | 500 | 22.1815 |
| **MA — Baldwinian Repair** | `strategy="repair"`, `budget=20`, `baldwinian` | 54 / 64 (84.4%) | False | 500 | 10.1404 |
| **MA — Default Config** | `strategy="repair"`, `budget=20`, `lamarckian`, `pop=100` | **64 / 64 (100%)** | **True** | **4–5** | **0.0699–0.0787** |
| **MA — 2007 Paper Baseline** | `pop=50`, `gen=50`, `cross=0.9`, `mut=0.005`, `roulette`, `one_point`, `skip_invalid=False`, `budget=64` | **64 / 64 (100%)** | **True** | **3** | **0.0175** |

### Key Takeaways (Why Each Result Happened)
1. **Why Pure GA Fails:** Without local search, `ga.py` plateaus at `41/64` because Knight's Tour is strictly sequential—random crossover and mutation easily break valid prefixes.
2. **Why Repair Beats Hill Climbing:** `hill_climbing` tries blind single-gene changes and re-decodes the whole path each step (`22.1815s`, stuck at `47/64`), whereas Warnsdorff `repair` looks directly at valid neighbor degrees in one pass.
3. **Why Lamarckian Beats Baldwinian:** Under `baldwinian` mode, repaired paths are not saved into the chromosome, so offspring keep starting from broken genes and stall around `54/64`. Saving repairs (`lamarckian`) lets the population build on valid sub-tours and converge in `3–5` generations.
4. **Baseline vs. Default:** Running Al-Gharaibeh et al. (2007)'s exact configuration solved `8x8` in 3 generations (`0.0175s`) because of the smaller population (`50`) and full single-pass repair (`budget=64`, `skip_invalid=False`), confirming our code reproduces the paper's fast convergence.

### When Each Algorithm Wins (Project Comparison)
- **Backtracking + Warnsdorff (`M1`):** Fastest single-solution deterministic solver on almost any feasible $n \times n$ board, whereas plain DFS without Warnsdorff struggles on larger boards.
- **Pure GA (`M2`):** Demonstrates evolutionary exploration and why unguided search suffers from fitness plateaus on constrained path problems.
- **Memetic Algorithm (`M3`):** Clearly outperforms Pure GA (`100%` tour completion in `< 0.08s` vs. `41/64` failure in `1.43s`) by pairing GA diversity with Warnsdorff repair, while offering tunable local-search and learning modes.

---

## 5. Member 3 (Duaa Amer) — Contributions
- Implemented `src/local_search.py` (`_decode_path`, `_evaluate_fitness`, `_warnsdorff_degree`, `repair_chromosome` with random tie-breaking and a fitness guard, `hill_climb`, and `apply_local_search`).
- Implemented `src/ma.py` (`MemeticAlgorithmSolver`) via composition over `GeneticAlgorithmSolver`, supporting feasibility checks, fitness caching, `roulette` / `tournament` selection, `lamarckian` / `baldwinian` learning, and early stopping.
- Conducted the literature review linking Al-Gharaibeh et al. (2007) with Moscato & Cotta (2010), Whitley et al. (1994), and Ali & Moscato (2024), and benchmarked the paper baseline against alternative MA configurations.