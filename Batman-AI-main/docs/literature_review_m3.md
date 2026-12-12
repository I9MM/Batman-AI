# Member 3 Literature Review: Memetic Algorithms for the Knight's Tour Problem

**Student:** Member 3, Duaa Amer (MA Lead)  
**Assigned Topic:** Memetic Algorithm (Hybrid GA + Local Search) for Knight's Tour  
**Primary Paper Reviewed:**  
J. Al-Gharaibeh, Z. Qawagneh, and H. Al-Zahawi, "Genetic Algorithms with Heuristic – Knight's Tour Problem," in *Proceedings of the International Conference on Genetic and Evolutionary Methods (GEM)*, 2007, pp. 177–181.

---

### 1. Problem Addressed
The paper investigates solving the $8 \times 8$ open Knight's Tour problem (visiting all 64 squares once in 63 legal L-shaped moves) using evolutionary computation. Pure Genetic Algorithms (GAs) usually fail to find complete tours on $8 \times 8$ boards because random crossover and mutation frequently cause illegal moves (jumping off the board or revisiting a square), which invalidates the rest of the path. On the other hand, plain Depth-First Search (DFS) with backtracking is very sensitive to the starting square and failed in 83% of their test runs. To fix this, the authors combine a GA with Warnsdorff's heuristic as an inline repair mechanism, an approach that matches the formal definition of a **Lamarckian Memetic Algorithm** (combining population-based global search with individual heuristic refinement, per Moscato & Cotta, 2010).

### 2. Methodology & Key Findings
1. **Move-Based Representation & Fitness:** Each chromosome represents a sequence of 63 moves using 3-bit codes (`000` to `111`, corresponding to integers `0..7` for the 8 knight directions). Starting from a given square, moves are decoded step by step, and fitness equals the number of consecutive legal moves before the first illegal move (1 to 63).
2. **GA Operators:** The authors used population size `50`, `50` generations, roulette wheel selection (replacing up to the worst 25% of the population), one-point crossover (`85%–95%`), and `0.5%` mutation rate.
3. **Warnsdorff Heuristic Repair (Lamarckian Adaptation):** Whenever an illegal move is reached during evaluation, the algorithm checks all legal unvisited neighbor squares from the current square and picks the one with the **fewest onward legal moves** (Warnsdorff's rule). Crucially, it overwrites the invalid gene directly inside the chromosome so the repaired sequence is passed to the next generation (Lamarckian adaptation, citing Whitley et al., 1994).
4. **Experimental Results (320 Runs = 5 runs × 64 squares):**
   - **GA with Warnsdorff Heuristic (MA Baseline):** Found **12,084** distinct tours (`1.51%` hit ratio), averaged **4.9 generations** to reach the first tour, and failed in only **0.94% (~1%)** of runs (3 out of 320).
   - **Why Both GA and Heuristic Are Needed:** Running the heuristic repair on random populations *without* GA evolution ("Heuristic only") dropped total tours to `1,979` and increased the failure rate to **20.3%** (`65/320` failed). Using GA with random repair (Gordon & Slocum, 2004) required `20,000` generations and still failed in **6%** of runs, while plain backtracking failed in **83%**.

### 3. Relevance & Mapping to Our Implementation (`src/local_search.py` & `src/ma.py`)
Our Memetic Algorithm (`MemeticAlgorithmSolver`) directly implements the core idea of Al-Gharaibeh et al. (2007) within the general Memetic framework (Moscato & Cotta, 2010; Ali & Moscato, 2024), while adding several practical extensions:

- **Direct Alignment with the Paper:**
  - `src/ga.py` and `src/local_search.py` use the exact same 8-direction `KNIGHT_MOVES` ordering (`0..7`) shown in Figure 2 of the paper.
  - `repair_chromosome` in `src/local_search.py` computes `_warnsdorff_degree` for valid unvisited moves and overwrites invalid genes in-place (`lamarckian` mode).
  - `src/ma.py` supports the paper's exact baseline parameters (`selection="roulette"`, `crossover_type="one_point"`, `skip_invalid=False`, `population_size=50`, `generations=50`, `crossover_rate=0.9`, `mutation_rate=0.005`, `local_search_budget=64`).

- **Extensions Beyond the Paper:**
  1. **Generalized $n \times n$ Support & Feasibility Check:** Unlike the paper's fixed $8 \times 8$ board, `ma.py` supports user-selected $n \times n$ sizes and rejects mathematically impossible boards upfront using `check_tour_feasibility`.
  2. **Random Tie-Breaking & Safety Guard:** When multiple moves tie for the lowest Warnsdorff degree, `repair_chromosome` picks randomly among them (`random.choice`) to keep population diversity. Because `ga.py` uses `skip_invalid=True` by default, a fitness guard ensures repair never degrades a chromosome's score.
  3. **Alternative Local Search & Learning Modes:** We added stochastic `hill_climb` and `both` strategies alongside `repair`, plus a `baldwinian` learning switch (`learning_mode="baldwinian"`), fitness caching, elitism, and early stopping.
  4. **Observed Validation ($8 \times 8$, start `(0, 0)`):** Pure GA plateaued at `41/64` (`1.4295s`), `hill_climbing` MA reached `47/64` (`22.1815s`), `baldwinian` repair reached `54/64` (`10.1404s`, confirming why Lamarckian inheritance is needed for sequential paths), while Lamarckian Warnsdorff MA solved `64/64` in `5` generations (`0.0787s` default) and `3` generations (`0.0175s` under the 2007 baseline configuration).

### 4. References (IEEE Style)
[1] J. Al-Gharaibeh, Z. Qawagneh, and H. Al-Zahawi, "Genetic Algorithms with Heuristic – Knight's Tour Problem," in *Proc. Int. Conf. Genetic and Evolutionary Methods (GEM)*, 2007, pp. 177–181.  
[2] V. S. Gordon and T. J. Slocum, "The Knight's Tour – Evolutionary vs. Depth-First Search," in *Proc. IEEE Congr. Evolutionary Computation (CEC)*, 2004, pp. 1435–1440.  
[3] P. Moscato and C. Cotta, "A modern introduction to memetic algorithms," in *Handbook of Metaheuristics*, M. Gendreau and J.-Y. Potvin, Eds. Boston, MA, USA: Springer, 2010, pp. 141–183.  
[4] D. Whitley, V. S. Gordon, and K. Mathias, "Lamarckian evolution, the Baldwin effect and function optimization," in *Parallel Problem Solving from Nature (PPSN III)*, 1994, pp. 6–15.  
[5] S. Ali and P. Moscato, "A Memetic Algorithm To Find a Hamiltonian Cycle in a Hamiltonian Graph," *arXiv preprint arXiv:2403.07886*, 2024.