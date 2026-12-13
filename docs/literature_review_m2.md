# Member 2 Literature Review: Genetic Algorithm Representations and Operators

**Student:** Member 2, Sara Mohamed Abdelhakim Nour El-Din Ismail  (GA Lead)  
**Assigned Topic:** Chromosome encoding, genetic operators and repair for permutation/path problems  
**Paper Reviewed:**  
P. Larrañaga, C. M. H. Kuijpers, R. H. Murga, I. Inza and S. Dizdarevic, "Genetic Algorithms for the Travelling Salesman Problem: A Review of Representations and Operators," *Artificial Intelligence Review*, vol. 13, pp. 129–170, 1999.

---

### 1. Problem Addressed
The Travelling Salesman Problem (TSP) asks for the shortest closed route that visits every city exactly once. Like the Knight's Tour, a solution is an ordering in which every element must appear exactly once, so a randomly recombined individual is very likely to be an invalid tour. The paper is a literature study of how Genetic Algorithms (GAs) have been adapted to this kind of problem: which chromosome representations have been proposed, which crossover and mutation operators go with each representation, and which combinations work best in practice.

### 2. Methodology & Key Findings
1. **Representations reviewed (Section 4):** binary, path, adjacency, ordinal and matrix representations. The authors point out that with the classical operators the offspring are often not valid tours (the operators are "not closed"), which is the reason repair operators were designed. For example, with the binary representation each city is a ⌈log₂n⌉-bit string and the classical operators can produce illegal tours, and an adjacency list can describe several disconnected sub-cycles instead of one tour.
2. **Path representation is the most used:** the cities are listed in visiting order, and most TSP-specific operators were built for it. The paper describes crossovers such as PMX, CX, OX1, OX2, POS, ER (edge recombination), AP and VR, and mutations such as displacement (DM), exchange (EM), insertion (ISM), simple inversion (SIM), inversion (IVM) and scramble (SM). Simple inversion is noted as the basis of the 2-opt heuristic.
3. **Hybridisation with local search (Section 5):** the authors note that GAs are not well suited to finely tuned local search, and describe the structure used by many authors (following Goldberg's suggestion): build a random or seeded population, apply local search (e.g. 2-opt or Or-opt) to each individual, create offspring with genetic operators, improve them with local search, and reduce the population by selection. In their words, the GA finds the "hills" and the local search climbs them. They also warn that seeding must be done carefully, because a population with little variety may converge quickly to a local optimum.
4. **Experiments (Section 6):** a steady-state GA following GENITOR (one new individual per iteration replaces the worst, if better), population 200, mutation probability 0.01, selective pressure 1.90, stopping after 1000 iterations without improvement of the average cost or at 50,000 evaluations. Each of the 48 crossover × mutation combinations (8 × 6) was run 10 times on three instances: the 47 capitals of the Spanish peninsular provinces, Grötschel's 24-city and 48-city problems. Significance was tested with Kruskal–Wallis (α = 0.05).
5. **Results:** the crossovers ER, OX1, POS and OX2 and the mutations DM, IVM and ISM gave the best results across the three files. On Grötschel48 the best run reached 5074 against an optimum of 5046; the optimum itself was reached with ER + SIM after relaxing the stopping condition and increasing the population size. The authors state that three test files do not allow the results to be generalised to other TSP instances.

### 3. Relevance to Our Project
This review explains the design choices, and the limits, of our GA in `src/ga.py`:
- **Our encoding.** A chromosome is a list of n² − 1 genes, each an index 0–7 into the eight knight moves (`KNIGHT_MOVES`). Unlike a TSP path representation, this encoding is always "closed" under our operators (any list of 0–7 values is a legal chromosome), but, as the paper warns for binary and adjacency representations, most chromosomes decode to an *invalid* tour that leaves the board or revisits a square.
- **Our repair.** `_decode` follows the genes from the start square. With `skip_invalid=True`, a gene that leads off the board or onto a visited square is skipped instead of ending the path. This is a simple decoding-time repair of the kind the paper says these representations need. Fitness is the number of valid moves decoded (`len(path) − 1`), so a complete tour has fitness n² − 1.
- **Our operators.** We use tournament selection (or a top-30% pool), single- or two-point crossover, single-gene random mutation and elitism. These are the classical operators, and the paper's main message is that they disrupt good sub-tours on ordering problems. This matches our M5 benchmarks, where the GA produced long partial paths but no complete tour under the tested settings.
- **Why we built the MA.** Section 5 is the motivation for Member 3's Memetic Algorithm (`src/ma.py`): adding a problem-specific local search (Warnsdorff-guided repair in our case) to the GA, which is exactly the GA + local search structure the paper describes.
- **Experimental method.** The paper's protocol (fixed parameters, several runs per configuration, a non-parametric significance test, and an explicit warning about generalising from few instances) is a good model for our own GA experiments.

### 4. Citation (IEEE Style)
[1] P. Larrañaga, C. M. H. Kuijpers, R. H. Murga, I. Inza and S. Dizdarevic, "Genetic algorithms for the travelling salesman problem: A review of representations and operators," *Artificial Intelligence Review*, vol. 13, no. 2, pp. 129–170, 1999, doi: 10.1023/A:1006529012972.
