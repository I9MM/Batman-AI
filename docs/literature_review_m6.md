# Member 6 Literature Review: A Divide-and-Conquer Algorithm for the Knight's Tour

**Student:** Member 6, Ziad Nasser Ali Mekky(Documentation & Research Lead)  
**Assigned Topic:** Exact constructive algorithms and the theory of the Knight's Tour problem  
**Paper Reviewed:**  
I. Parberry, "An Efficient Algorithm for the Knight's Tour Problem," *Discrete Applied Mathematics*, vol. 73, no. 3, pp. 251–260, 1997.

---

### 1. Problem Addressed
The paper studies how to *construct* a knight's tour on an n × n board quickly and for any size, rather than search for one. It defines the knight's graph (one vertex per square, an edge for each knight move; n² vertices and 4n² − 12n + 8 edges), so that an open tour is a Hamiltonian path and a closed tour is a Hamiltonian cycle on that graph. It recalls the known existence results: an n × n board has a closed tour if and only if n ≥ 6 is even, and an open tour if and only if n ≥ 5. Closed tours are impossible on odd boards because the knight alternates square colours and an odd board has one more square of one colour. The paper also mentions that a neural-network approach had been proposed (Takefuji and Lee) but appears to be of little use in practice.

### 2. Methodology & Key Findings
1. **Structured tours and divide and conquer (Section 2, Theorem 2.1):** a tour is *structured* if it contains a fixed set of moves at the four corners of the board. For every even n ≥ 6 there is a structured closed tour on n × n and n × (n+2) boards, constructible in O(n²) time. Base cases for 6 ≤ n ≤ 10 (6×6, 6×8, 8×8, 8×10, 10×10, 10×12) were found by a random-walk algorithm. For n ≥ 12 the board is split into four quadrants as evenly as possible, a structured tour is built in each quadrant, and the four tours are joined by deleting four edges at the inside corners and adding four replacement edges.
2. **Complexity and speed:** with T(n) = 4T(n/2) + O(1) the running time is O(n²), which is linear in the number of squares. The author reports tours of size up to 1000 × 1000 in under 11 seconds on a SUN SPARC 2.
3. **Special tours (Theorems 2.2, 2.5, Lemmas 2.3–2.4, Corollary 2.6):** the same construction gives quadrisected tours (the tour finishes one quadrant before moving to the next), tours symmetric under 180° rotation for all even n ≥ 8, tours symmetric under 90° rotation for even n ≥ 10 not divisible by 4, and tours on odd n ≥ 5 boards with one corner square missing.
4. **Parallel versions (Section 3):** the algorithm runs in O(n²/p) on p processors for several parallel architectures, and in O(1) time on an n²-processor CREW PRAM or a mesh with buses.

### 3. Relevance to Our Project
This paper is the theoretical background for the whole project:
- **Input validation.** The existence results in Section 1 are the rules our `src/board.py` checks before any search: no tour for n = 2, 3, 4; no closed tour on odd n; open tours from n ≥ 5. The README's "Mathematical Background" section should cite this paper (and Cull & De Curtins, 1978, which Parberry cites for the same results).
- **Problem formulation.** Defining tours as Hamiltonian paths/cycles on the knight's graph is the same view used in Member 3's Memetic Algorithm paper (Ali & Moscato, 2024), which links our GA/MA work to graph search.
- **A baseline for "Similar Applications".** Parberry shows that a deterministic O(n²) construction can produce tours of 1000 × 1000 almost instantly. Our three methods (Backtracking with Warnsdorff ordering, GA and MA) are general search methods taught in the course, not the fastest possible method for this problem. Stating this honestly in the report explains why our experiments compare *search* algorithms and why the GA struggles on large boards where a constructive method does not.
- **Possible extension.** The divide-and-conquer idea (solve four quadrants, then join them) could be added as a fourth solver, or used to seed the GA/MA population with good partial tours.

### 4. Citation (IEEE Style)
[1] I. Parberry, "An efficient algorithm for the Knight's tour problem," *Discrete Applied Mathematics*, vol. 73, no. 3, pp. 251–260, 1997, doi: 10.1016/S0166-218X(96)00010-8.  
[2] P. Cull and J. De Curtins, "Knight's tour revisited," *Fibonacci Quarterly*, vol. 16, no. 3, pp. 276–285, 1978.
