# Source Branch Audit

The supplied repository archive contains remote-tracking refs for `origin/dev`, `origin/feature/ga`, `origin/feature/ga-tests`, and `origin/feature/ma`.

- The checked-out `main` snapshot has pending stubs in `src/ga.py`, `src/ma.py`, and `src/local_search.py`.
- `origin/feature/ga` contains the GA implementation.
- `origin/feature/ma` contains the MA implementation and local-search functions.
- `origin/dev` contains the integrated GA/MA/local-search implementations.
- `origin/feature/ga-tests` contains `tests/test_ga.py`.

M5 benchmark runs should be executed from the integrated branch (or after those implementations are merged). The M5 benchmark runner detects pending stubs and stops instead of recording fake algorithm results.
