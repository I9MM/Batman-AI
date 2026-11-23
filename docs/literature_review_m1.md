# Member 1 Literature Review: Backtracking and Warnsdorff's Heuristic

**Student:** Member 1 (Team Leader & Backtracking Lead)  
**Assigned Topic:** Analysis of Backtracking and Warnsdorff's Heuristic for Knight's Tour  
**Paper Reviewed:**  
Squirrel, D., & Cull, P. (1996). *A most effective algorithm for finding knight's tours*. Technical Report, Department of Computer Science, Oregon State University. (Followed by Cull & De Curtins, *Knight's Tour Revisited*, Congressus Numerantium, 1978).

---

### 1. Problem Addressed
The paper investigates the computational complexity and empirical efficiency of solving the Knight's Tour problem on rectangular and square chessboards. While the Knight's Tour is equivalent to finding a Hamiltonian path in a knight's move graph (which is NP-complete for general graphs), Warnsdorff proposed a greedy heuristic in 1823: at each step, move the knight to an unvisited square that has the smallest number of available onward moves. The authors evaluate under what conditions Warnsdorff's rule succeeds in linear time $O(n^2)$ without backtracking, and identify failure modes and tie-breaking requirements.

### 2. Methodology & Key Findings
1. **Warnsdorff's Degree Invariant:** Squares on the perimeter and near corners have intrinsically lower degrees (2 or 3 onward moves), while center squares have up to 8. Prioritizing low-degree squares forces the knight to visit outer boundaries first, preventing isolated "islands" from forming.
2. **Failure Modes & Tie-Breaking:** Pure Warnsdorff fails when two or more candidate moves share the minimum onward degree. Random tie-breaking frequently leads to early dead-ends on larger boards ($n \ge 8$). However, breaking ties by preferring candidates furthest from the center (or with smaller secondary degrees) dramatically increases success rates to nearly 100% with zero backtracks for boards up to $n = 76$.
3. **Complexity Analysis:** Standard depth-first search exhibits $O(8^{n^2})$ worst-case exponential complexity. Guided by Warnsdorff with distance-from-center tie breaking, the search tree is pruned so severely that the algorithm operates in $O(n^2)$ practical time, making it suitable for real-time visualization and large chessboard dimensions.

### 3. Relevance to Our Project
This literature directly guided our implementation of `src/backtracking.py`:
- We adopted Warnsdorff's heuristic as the primary ordering strategy over candidate moves.
- We integrated Euclidean distance from center as the primary tie-breaker, with secondary Warnsdorff degree as an alternate configurable mode.
- We retained unordered DFS as a baseline benchmark, allowing our team to experimentally illustrate the astronomical difference between $O(8^{n^2})$ unguided search (183,634 nodes on $n=6$) and $O(n^2)$ guided search (35 nodes on $n=6$).

### 4. Citation
- Cull, P., & De Curtins, J. (1978). *Knight's Tour Revisited*. Congressus Numerantium, 21, 63-85.
- Squirrel, D., & Cull, P. (1996). *A Most Effective Algorithm for Finding Knight's Tours*. Oregon State University Tech Report 96-30-07.
