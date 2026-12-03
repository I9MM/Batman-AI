# Literature Review – M5 (Experiments & QA)

## Gordon and Slocum (2004): The Knight's Tour – Evolutionary vs. Depth-First Search

**Research problem.** The paper studies the standard 8×8 Knight's Tour and directly compares a genetic algorithm (GA) with depth-first search using backtracking. The goal is to understand how reliably the two approaches find complete tours from different starting squares.

**Methods.** The authors encode a candidate tour as a 192-bit chromosome: 64 move instructions, with three bits per move. Fitness is the number of consecutive legal, non-repeated moves before the candidate reaches an illegal move or revisits a square. They use an elitist simple genetic algorithm and introduce a repair procedure that tries alternative move codes when a partial tour reaches a dead end. Their GA experiment uses a population of 50, 20,000 generations, one-point crossover at 80%, and a 1% bit-mutation rate. They also compare GA-plus-repair with repair applied to randomly generated strings, and benchmark both against backtracking.

**Main findings.** Their initial GA without repair did not produce complete tours, even after millions of strings had been evaluated. Adding repair made complete tours possible. In the reported experiments, the GA-based approach found solutions more consistently across arbitrary initial conditions, while depth-first search found more solutions under certain conditions. The paper therefore does not establish that evolutionary search is universally faster or better; performance depends on the starting condition and the repair/search design.

**Relevance to our project.** This is a particularly close match because it evaluates the same Knight's Tour problem and compares an evolutionary method with backtracking. It supports our decision to measure more than execution time: success rate, coverage/fitness, number of iterations or generations, and repeatability across starting squares are all relevant. It also gives a research-based explanation for why a GA can plateau at a partial tour and why repair/local improvement can help. Our implementation is not identical: it uses a move-index chromosome and a skip-invalid decoding/repair behavior, while the paper uses a 3-bit encoding and explicit repair. Therefore, its numerical results must not be compared directly with ours. Our experiments should test our own implementations under a common board size, start square, time/iteration budget, and repeated random seeds.

**Limitations.** The study focuses on 8×8 boards and its particular encoding, repair method, and computing environment. Its reported runtime is hardware- and implementation-specific. It does not evaluate our Memetic Algorithm implementation. It is best used as methodological background, not as a direct performance baseline.

## Reference (IEEE style)
V. S. Gordon and T. J. Slocum, “The Knight's Tour – Evolutionary vs. Depth-First Search,” in *Proceedings of the 2004 Congress on Evolutionary Computation (CEC 2004)*, Portland, OR, USA, 2004, pp. 1435–1442, doi: 10.1109/CEC.2004.1331065.

Paper record: IEEE Xplore, DOI 10.1109/CEC.2004.1331065. An accessible copy was consulted for the technical summary.
