# Backtracking and Warnsdorff Heuristic: Design & Specification

**Author:** Member 1 (Team Leader & Backtracking Lead)  
**Module:** `src/backtracking.py`, `src/board.py`, `src/result.py`

---

## 1. Algorithmic Overview

The Backtracking solver searches for an ordered sequence of $(r_k, c_k)_{k=1}^{n^2}$ coordinates such that:
1. $(r_1, c_1)$ equals the requested `start` coordinate.
2. Every step $(r_{k-1}, c_{k-1}) \to (r_k, c_k)$ is a valid knight jump:
   $$\Delta r = |r_k - r_{k-1}|, \quad \Delta c = |c_k - c_{k-1}|, \quad (\Delta r, \Delta c) \in \{(1, 2), (2, 1)\}$$
3. Every cell on the $n \times n$ board is visited exactly once:
   $$\bigcup_{k=1}^{n^2} \{(r_k, c_k)\} = \{0, \dots, n-1\} \times \{0, \dots, n-1\}$$
4. If `closed=True`, the final cell must be able to return to start:
   $$(r_{n^2}, c_{n^2}) \to (r_1, c_1) \text{ is a valid knight move.}$$

**Closed-tour search.** One unvisited neighbour of the start is always kept free until the last move, moves that would leave a neighbouring square with no exit are skipped, and if the search from the start exhausts its node budget it is repeated from other anchor squares; the closed cycle found is then rotated so that it begins at the requested start.

---

## 2. Warnsdorff's Heuristic & Tie-Breaking

### Heuristic Rule
At step $k$ at position $(r, c)$, let $C$ be the set of unvisited legal knight neighbors:
$$C = \{(nr, nc) \in \text{LegalMoves}(r, c) \mid \text{visited}[nr][nc] = \text{False}\}$$

For each candidate $(nr, nc) \in C$, compute its onward unvisited degree:
$$\deg(nr, nc) = |\{(nnr, nnc) \in \text{LegalMoves}(nr, nc) \mid \text{visited}[nnr][nnc] = \text{False}\}|$$

Sort candidates in ascending order of $\deg(nr, nc)$.

### Tie-Breaking
When multiple candidates have equal minimum degree:
1. **Distance from Center:** We prefer squares furthest from the board center $((n-1)/2, (n-1)/2)$. Outer squares have naturally fewer connections and will become isolated if neglected.
   $$\text{dist}^2(r, c) = (r - (n-1)/2)^2 + (c - (n-1)/2)^2$$
2. **Secondary Degree (Pohl's Heuristic):** Sum of the degrees of the candidate's onward neighbors. This refinement is based on the seminal work of Ira Pohl [5], who introduced this multi-level approach to solve the limitations of simple greedy heuristic search.

---

## 3. Safeguards & Complexity

| Mode | Worst-Case Time | Average Empirical Time ($n=8$) | Space Complexity |
| :--- | :--- | :--- | :--- |
| **Plain DFS** | $O(8^{n^2})$ | $> 10 \text{ hours}$ (aborts via timeout) | $O(n^2)$ recursion stack |
| **Warnsdorff DFS** | $O(8^{n^2})$ worst-case | $< 0.001 \text{ seconds}$ (linear path) | $O(n^2)$ stack + visited matrix |

### Implemented Safeguards
- **Timeout Guard:** Checks wall-clock time every 512 node expansions to avoid syscall overhead while guaranteeing prompt termination without GUI lockup.
- **Node Expansion Guard:** Sets an upper bound `max_nodes` on recursive calls.
- **Iterative DFS Fallback:** Implements an explicit stack-based DFS to prevent Python `RecursionError` on boards where $n^2 > 1000$.
- **Mathematical Pre-Screening:** Immediately rejects $n \in \{2, 3, 4\}$, odd-board closed tours, and invalid parity start squares on $5 \times 5$ boards before initiating search.