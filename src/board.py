from typing import List, Tuple, Optional

KNIGHT_MOVES: List[Tuple[int, int]] = [
    (-2, -1), (-2, 1),
    (-1, -2), (-1, 2),
    (1, -2),  (1, 2),
    (2, -1),  (2, 1),
]

def is_valid_position(row: int, col: int, n: int) -> bool:
    return 0 <= row < n and 0 <= col < n

def is_knight_move(r1: int, c1: int, r2: int, c2: int) -> bool:
    dr = abs(r1 - r2)
    dc = abs(c1 - c2)
    return (dr == 1 and dc == 2) or (dr == 2 and dc == 1)

def get_legal_moves(row: int, col: int, n: int) -> List[Tuple[int, int]]:
    moves = []
    for dr, dc in KNIGHT_MOVES:
        nr, nc = row + dr, col + dc
        if 0 <= nr < n and 0 <= nc < n:
            moves.append((nr, nc))
    return moves

def check_tour_feasibility(n: int, start: Optional[Tuple[int, int]] = None, closed: bool = False) -> Tuple[bool, str]:
    if n <= 0:
        return False, f"Invalid board size n={n}. Size must be a positive integer."

    if start is not None:
        r, c = start
        if not is_valid_position(r, c, n):
            return False, f"Start square ({r}, {c}) is out of bounds for {n}x{n} board."

    if n == 1:
        if closed:
            return False, "Closed knight's tour is impossible for n=1 (requires re-entrant move)."
        return True, "Trivial single-cell tour."

    if n in (2, 3, 4):
        return False, f"No knight's tour exists for n={n} (proven mathematically)."

    if closed:
        if n % 2 != 0:
            return False, f"Closed knight's tour is impossible for odd board size n={n} (bipartite parity constraint)."
        return True, f"Closed tour is feasible for even size n={n}."

    if n % 2 != 0 and start is not None:
        r, c = start
        if (r + c) % 2 != 0:
            return False, f"For odd {n}x{n} board, open tour is impossible from square ({r}, {c}) due to color parity."

    return True, f"Tour is feasible for board size n={n}."

def validate_tour(path: List[Tuple[int, int]], n: int, closed: bool = False) -> Tuple[bool, str]:
    if n <= 0:
        return False, f"Invalid board size: {n}."

    total_cells = n * n

    if not path:
        return False, "Path is empty."

    if n == 1:
        if len(path) == 1 and is_valid_position(path[0][0], path[0][1], 1):
            if closed:
                return False, "Closed tour impossible for 1x1 board."
            return True, "Valid trivial 1x1 tour."
        return False, f"Invalid path for 1x1 board: {path}."

    if len(path) != total_cells:
        return False, f"Incomplete tour: path covers {len(path)} of {total_cells} squares."

    sr, sc = path[0]
    if not is_valid_position(sr, sc, n):
        return False, f"Start position ({sr}, {sc}) is out of bounds."

    visited = {(sr, sc)}

    for idx in range(1, total_cells):
        curr_r, curr_c = path[idx]

        if not is_valid_position(curr_r, curr_c, n):
            return False, f"Move {idx + 1} at ({curr_r}, {curr_c}) is out of bounds."

        if (curr_r, curr_c) in visited:
            return False, f"Square ({curr_r}, {curr_c}) visited multiple times at move {idx + 1}."

        prev_r, prev_c = path[idx - 1]
        if not is_knight_move(prev_r, prev_c, curr_r, curr_c):
            return False, f"Illegal knight move from ({prev_r}, {prev_c}) to ({curr_r}, {curr_c}) at step {idx + 1}."

        visited.add((curr_r, curr_c))

    if closed:
        last_r, last_c = path[-1]
        if not is_knight_move(last_r, last_c, sr, sc):
            return False, f"End square ({last_r}, {last_c}) cannot reach start ({sr}, {sc}) with a knight move (not closed)."

    return True, "Valid complete tour."

def is_valid_tour(path: List[Tuple[int, int]], n: int, closed: bool = False) -> bool:
    valid, _ = validate_tour(path, n, closed=closed)
    return valid

def format_board(n: int, path: List[Tuple[int, int]]) -> str:
    grid = [[0] * n for _ in range(n)]
    for step, (r, c) in enumerate(path, start=1):
        if is_valid_position(r, c, n):
            grid[r][c] = step

    max_val = max((grid[r][c] for r in range(n) for c in range(n)), default=0)
    col_width = max(len(str(max_val)), len(str(n * n)), 2) + 1

    lines = []
    separator = "+" + "+".join(["-" * (col_width + 1) for _ in range(n)]) + "+"
    lines.append(separator)

    for r in range(n):
        row_str = "|"
        for c in range(n):
            val = grid[r][c]
            val_str = str(val) if val > 0 else "."
            row_str += f" {val_str:>{col_width}}|"
        lines.append(row_str)
        lines.append(separator)

    return "\n".join(lines)

class Board:

    def __init__(self, n: int) -> None:
        if n <= 0:
            raise ValueError(f"Board dimension must be positive, got {n}")
        self.n = n
        self.total_squares = n * n
        self.grid = [[0] * n for _ in range(n)]
        self.path: List[Tuple[int, int]] = []

    def reset(self) -> None:
        self.grid = [[0] * self.n for _ in range(self.n)]
        self.path.clear()

    def place_knight(self, row: int, col: int) -> bool:
        if not is_valid_position(row, col, self.n):
            return False
        if self.grid[row][col] != 0:
            return False

        if self.path:
            lr, lc = self.path[-1]
            if not is_knight_move(lr, lc, row, col):
                return False

        step = len(self.path) + 1
        self.grid[row][col] = step
        self.path.append((row, col))
        return True

    def remove_last(self) -> Optional[Tuple[int, int]]:
        if not self.path:
            return None
        r, c = self.path.pop()
        self.grid[r][c] = 0
        return (r, c)

    def is_complete(self) -> bool:
        return len(self.path) == self.total_squares

    def unvisited_neighbors(self, row: int, col: int) -> List[Tuple[int, int]]:
        neighbors = []
        for dr, dc in KNIGHT_MOVES:
            nr, nc = row + dr, col + dc
            if 0 <= nr < self.n and 0 <= nc < self.n and self.grid[nr][nc] == 0:
                neighbors.append((nr, nc))
        return neighbors

    def degree(self, row: int, col: int) -> int:
        count = 0
        for dr, dc in KNIGHT_MOVES:
            nr, nc = row + dr, col + dc
            if 0 <= nr < self.n and 0 <= nc < self.n and self.grid[nr][nc] == 0:
                count += 1
        return count

    def render(self) -> str:
        return format_board(self.n, self.path)