import csv
from pathlib import Path
from experiments.run_m5_benchmarks import partial_path_is_valid
from src.board import check_tour_feasibility, is_valid_tour

def test_partial_path_validator_rejects_repeated_square():
    assert not partial_path_is_valid([(0,0),(2,1),(0,0)],5,(0,0))

def test_partial_path_validator_rejects_illegal_knight_move():
    assert not partial_path_is_valid([(0,0),(1,1)],5,(0,0))

def test_partial_path_validator_accepts_legal_prefix():
    assert partial_path_is_valid([(0,0),(2,1),(4,2)],5,(0,0))

def test_infeasible_small_boards_are_rejected():
    for n in (2,3,4):
        ok,_=check_tour_feasibility(n,start=(0,0),closed=False)
        assert not ok

def test_five_by_five_start_parity_is_checked():
    assert check_tour_feasibility(5,start=(0,0),closed=False)[0]
    assert not check_tour_feasibility(5,start=(0,1),closed=False)[0]

def test_existing_benchmark_csv_has_expected_schema_and_rows():
    p=Path(__file__).resolve().parents[1]/'experiments'/'results'/'m5_algorithm_benchmark.csv'
    if not p.exists(): return
    with p.open(newline='',encoding='utf-8') as f: rows=list(csv.DictReader(f))
    assert len(rows)==220
    required={'algorithm','board_size','start_position','random_seed','success','tour_valid','execution_time','iterations','coverage_percentage'}
    assert required.issubset(rows[0])
    assert all(0 < float(r['coverage_percentage']) <= 100 for r in rows)
