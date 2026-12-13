"""Input validation and mathematical feasibility checks for Knight's Tour."""

from typing import Optional, Tuple
from src.board import check_tour_feasibility


def validate_inputs(
    size_str: str,
    row_str: str,
    col_str: str,
    closed: bool = False,
    max_board_size: int = 20,
) -> Tuple[bool, str, Optional[Tuple[int, int, int]]]:
    """Validate user inputs against bounds and Knight's Tour math rules.

    Returns:
        (is_valid, message, parsed_values)
        where parsed_values is (n, row, col) if valid, else None.
    """
    try:
        n = int(size_str.strip())
        r = int(row_str.strip())
        c = int(col_str.strip())
    except ValueError:
        return False, "Error: Please enter valid integer numbers.", None

    if n < 1:
        return False, "Error: Board size (n) must be at least 1.", None
    if n > max_board_size:
        return (
            False,
            f"Unsupported size: Max board size is {max_board_size}.",
            None,
        )

    if not (0 <= r < n and 0 <= c < n):
        return (
            False,
            f"Error: Start square must be between 0 and {n - 1}.",
            None,
        )

    feasible, reason = check_tour_feasibility(n, start=(r, c), closed=closed)
    if not feasible:
        return False, reason, None

    if n == 1:
        return True, "1x1 board is a trivial tour.", (n, r, c)

    return True, "", (n, r, c)