# Member 1 Literature Review: Backtracking and Warnsdorff's Heuristic

**Student:** Member 1 Yousef Sayed Elansari  (Team Leader & Backtracking Lead)  
**Assigned Topic:** Analysis of Backtracking and Warnsdorff's Heuristic for Knight's Tour  
**Primary Paper Reviewed:**  
S. Ganzfried, "A Simple Algorithm for Knight's Tours," REU Program in Mathematics, Oregon State University (advisor: P. Cull), Aug. 2004.

---

### 1. Problem Addressed
A knight's tour is a Hamiltonian path on the knight's graph (one vertex per square, an edge for each knight move). Finding a Hamiltonian path in an arbitrary graph is NP-complete, but for the knight's graph it is known exactly when a tour exists (an m × m board has one if and only if m ≥ 5) and linear-time constructions exist. The paper studies **Warnsdorff's rule** (1823), *"always move to an adjacent, unvisited square with minimal degree"*, where the degree of a square is its number of unvisited neighbours. It asks why the rule works, when it fails, and which **tie-breaking** methods make it reliable.

### 2. Methodology & Key Findings
1. **Why the rule works (Section 2):** a square of degree 0 can never be visited later, and a square of degree 1 can only be the last square, so low-degree squares must be visited early. The author proves that three squares can never be mutually adjacent (Lemma 2.1) and uses it to prove that *no tour can deviate from Warnsdorff's rule in its last four moves* (Theorem 2.2).
2. **Evolution of Heuristic Analysis:** Warnsdorff's original algorithm is randomized and prone to failure on large boards. While Ganzfried (2004) provides an excellent analysis of these failures, the formal foundation for Hamilton path search is rooted in the work of **Pohl (1967)**, published in *Communications of the ACM* [3]. We build upon Pohl's concepts to implement robust tie-breaking.
3. **Improved Tie-breaks:**
   - **Roth:** choose the successor with the *largest Euclidean distance from the centre of the board*. Roth's empirical results showed this failure rate was less than 1% on boards with fewer than 2000 rows.
   - **Pohl:** apply Warnsdorff's rule a second time, choosing the tied square whose unvisited neighbours have the *smallest sum of degrees* ("second-level" rule). This approach significantly outperforms standard random tie-breaking.

### 3. Relevance to Our Project
This research guided the design of `src/backtracking.py`:
- **Move ordering.** Our solver orders candidate moves by Warnsdorff degree (`_degree`). Warnsdorff alone is a greedy rule that can dead-end; our backtracking implementation guarantees we recover from failures.
- **Tie-breaking.** We implemented the exact improvements reviewed in this literature: `distance_from_center` (Roth) and `secondary_degree` (Pohl).
- **Baseline.** Plain DFS without ordering serves as our baseline, clearly demonstrating the exponential search cost on $n \ge 6$ boards compared to the linear-time Warnsdorff approach.
- **Evidence-based Design.** The inclusion of these tie-breakers directly addresses the random-selection failures identified by Ganzfried and others.

### 4. Citation (IEEE Style)
[1] S. Ganzfried, "A simple algorithm for knight's tours," REU Program in Mathematics, Oregon State Univ., Corvallis, OR, USA, 2004.  
[2] D. Squirrel and P. Cull, "A Warnsdorff-rule algorithm for knight's tours on square chessboards," REU Program, Oregon State Univ., 1996.  
[3] I. Pohl, "A method for finding Hamilton paths and knight's tours," *Communications of the ACM*, vol. 10, no. 7, pp. 446–449, 1967, doi: 10.1145/363427.363463.  
[4] P. Cull and J. De Curtins, "Knight's tour revisited," *Fibonacci Quarterly*, vol. 16, no. 3, pp. 276–285, 1978.