from pathlib import Path
import nbformat

ROOT = Path(__file__).resolve().parents[1]

def test_m5_notebooks_are_valid():
    for path in (ROOT / "notebooks").glob("*.ipynb"):
        nb = nbformat.read(path, as_version=4)
        nbformat.validate(nb)

def test_m1_raw_csv_is_preserved():
    import csv
    path = ROOT / "experiments" / "results" / "m1_backtracking_raw.csv"
    if not path.exists():
        return
    with path.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    assert rows
    assert "visited" in rows[0]
    assert "nodes_expanded" not in rows[0]
