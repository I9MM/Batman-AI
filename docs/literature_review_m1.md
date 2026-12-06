# Member 1 Literature Review: Backtracking and Warnsdorff's Heuristic

**Student:** Member 1 (Team Leader & Backtracking Lead)  
**Assigned Topic:** Analysis of Backtracking and Warnsdorff's Heuristic for Knight's Tour  
**Paper Reviewed:**  
S. Ganzfried, "A Simple Algorithm for Knight's Tours," REU Program in Mathematics, Oregon State University (advisor: P. Cull), Aug. 2004.

---

### 1. Problem Addressed
A knight's tour is a Hamiltonian path on the knight's graph (one vertex per square, an edge for each knight move). Finding a Hamiltonian path in an arbitrary graph is NP-complete, but for the knight's graph it is known exactly when a tour exists (an m × m board has one if and only if m ≥ 5) and linear-time constructions exist. The paper studies **Warnsdorff's rule** (1823), *"always move to an adjacent, unvisited square with minimal degree"*, where the degree of a square is its number of unvisited neighbours. It asks why the rule works, when it fails, and which **tie-breaking** methods make it reliable.

### 2. Methodology & Key Findings
1. **Why the rule works (Section 2):** a square of degree 0 can never be visited later, and a square of degree 1 can only be the last square, so low-degree squares must be visited early. The author proves that three squares can never be mutually adjacent (Lemma 2.1) and uses it to prove that *no tour can deviate from Warnsdorff's rule in its last four moves* (Theorem 2.2). Early deviations are possible, and most tours do deviate many times.
2. **Random tie-breaking fails on large boards:** Warnsdorff did not say how to break ties, so the basic algorithm breaks them at random, and it does not always work (the paper shows a failed path on 8 × 8). Citing Squirrel (1996), who ran 100 trials for every board size from 5 to 400, the rule succeeds over 85% of the time on most boards with m < 50 and over 50% for m < 100, but below 5% for m > 200 and never for m > 325. Ganzfried confirmed this and observed at least 98% success for m ≤ 25, except m = 7 (75%).
3. **Better tie-breaks:**
   - **Roth:** choose the successor with the *largest Euclidean distance from the centre of the board*. Roth reported that it first failed at 428 rows and failed less than 1% of the time on boards with fewer than 2000 rows.
   - **Pohl:** apply Warnsdorff's rule a second time, choosing the tied square whose unvisited neighbours have the *smallest sum of degrees*. Ganzfried found this "second-level" rule succeeded over 95% of the time on nearly all boards with m ≤ 100, against 81% (m = 50) and about 35% (m = 100) for the standard rule. Applying the rule many levels deep tends towards the cost of an exhaustive search.
4. **A deterministic linear-time algorithm (Section 3):** Squirrel and Cull replaced random tie-breaking with fixed *move orderings* (permutations of the 8 move types), switching ordering at fixed squares depending on m mod 8. Every single ordering fails on some board size, but their switching scheme gives a Warnsdorff-consistent algorithm that runs in linear time and needs less memory than other known algorithms. The paper completes one case of its correctness proof.

### 3. Relevance to Our Project
This paper directly guided `src/backtracking.py`:
- **Move ordering.** Our solver orders candidate moves by Warnsdorff degree (`_degree`) and explores them with depth-first backtracking. Warnsdorff alone is a greedy rule that can dead-end; backtracking guarantees we recover from those failures on the sizes we test.
- **Tie-breaking.** Our two configurable tie-breakers are exactly the two improvements described in the paper: `distance_from_center` (default) prefers the square furthest from the centre (Roth), and `secondary_degree` prefers the smallest sum of neighbour degrees (Pohl). The `'none'` option corresponds to Warnsdorff's original rule. (Note: the docstring of `_secondary_degree` should credit **Pohl**, not "Arnd's / Pohl's"; Arnd Roth's rule is the distance rule.)
- **Baseline.** Plain DFS without ordering is kept as a baseline. Our benchmarks show the difference: 183,634 nodes on n = 6 for unguided search against 35 nodes with Warnsdorff ordering.
- **Experiments.** The paper's evidence that random tie-breaking degrades as the board grows explains why we use a deterministic tie-break and why the board size and tie-break rule must be reported with every result.

### 4. Citation (IEEE Style)
[1] S. Ganzfried, "A simple algorithm for knight's tours," REU Program in Mathematics, Oregon State Univ., Corvallis, OR, USA, 2004.  
[2] D. Squirrel and P. Cull, "A Warnsdorff-rule algorithm for knight's tours on square chessboards," REU Program, Oregon State Univ., 1996.  
[3] I. Pohl, "A method for finding Hamilton paths and knight's tours," *Communications of the ACM*, vol. 10, pp. 446–449, 1967.  
[4] P. Cull and J. De Curtins, "Knight's tour revisited," *Fibonacci Quarterly*, vol. 16, no. 3, pp. 276–285, 1978.
