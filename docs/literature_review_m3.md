# Member 3 Literature Review: Memetic Algorithms for Hamiltonian Path and Cycle Problems

**Student:** Member 3, Duaa Amer (MA Lead)  
**Assigned Topic:** Memetic algorithms / hybrid GA + local search for permutation or path problems  
**Paper Reviewed:**  
S. Ali and P. Moscato, "A Memetic Algorithm To Find a Hamiltonian Cycle in a Hamiltonian Graph," *arXiv preprint arXiv:2403.07886*, Feb. 2024.

---

### 1. Problem Addressed
The paper tackles the problem of finding a Hamiltonian cycle in general Hamiltonian graphs, a classic NP-complete combinatorial path-finding challenge that directly generalises the closed Knight's Tour problem on a chessboard graph. Pure heuristic or exact backtracking methods can struggle on complex graph topologies (such as graphs with large treewidth), whereas standard evolutionary algorithms frequently stagnate in local optima because small ordering errors break valid path segments. The authors investigate whether a Memetic Algorithm (MA), combining population-based global search with problem-specific local search, can reliably verify Hamiltonicity and construct complete tours in practical time.

### 2. Methodology & Key Findings
1. **Hybrid MA Architecture:** Building on the foundational Memetic Algorithm paradigm (combining evolutionary exploration with individual local refinement), the proposed MA adapts an Asymmetric Travelling Salesperson Problem (ATSP) formulation and a polynomial-time reduction to the Symmetric TSP via transitive closure, boosted by powerful local search operators.
2. **Dynamic Graph Sparsification:** To keep local search fast and focused, the authors introduce a dynamic sparsification and augmentation technique that initially concentrates search on promising edges of the input graph and gradually augments them during evolution.
3. **Empirical Performance:** Evaluated on challenging benchmark graphs from the Flinders University Hamiltonian Cycle Problem Challenge Set (FHCPCS), including instances with large treewidth, the MA outperformed five recent state-of-the-art baseline approaches across the majority of test instances, demonstrating that hybridizing global recombination with targeted local improvement dramatically improves convergence reliability over non-hybrid search.

### 3. Relevance to Our Project
This study directly underpins the design and implementation of `src/local_search.py` and `src/ma.py` in our Knight's Tour solver:
- Just as Ali and Moscato pair evolutionary operators with structured local search to solve Hamiltonian graphs, our `MemeticAlgorithmSolver` combines `GeneticAlgorithmSolver` (`src/ga.py`) with `apply_local_search` (`src/local_search.py`).
- Because Knight's Tour chromosomes suffer from the same fragility observed in Hamiltonian path encodings, where a single illegal move invalidates the remainder of the tour, we apply Warnsdorff-guided `repair_chromosome` and `hill_climb` within a bounded `local_search_budget`, supporting both Lamarckian and Baldwinian learning modes.
- Our empirical comparison on an $8 \times 8$ board confirms the paper's core insight: pure GA plateaus on partial tours (e.g., 41/64 squares after 500 generations), while our MA reaches 64/64 valid tours in only a handful of generations.

### 4. Citation (IEEE Style)
[1] S. Ali and P. Moscato, "A Memetic Algorithm To Find a Hamiltonian Cycle in a Hamiltonian Graph," *arXiv preprint arXiv:2403.07886*, 2024.  
[2] P. Moscato and C. Cotta, "A modern introduction to memetic algorithms," in *Handbook of Metaheuristics*, M. Gendreau and J.-Y. Potvin, Eds. Boston, MA, USA: Springer, 2010, pp. 141–183.