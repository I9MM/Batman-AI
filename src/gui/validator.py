"""Input validation and mathematical feasibility checks for Knight's Tour."""

from typing import Optional, Tuple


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
    # 1. Check non-numeric or empty inputs
    try:
        n = int(size_str.strip())
        r = int(row_str.strip())
        c = int(col_str.strip())
    except ValueError:
        return False, "Error: Please enter valid integer numbers.", None

    # 2. Check supported board size range
    if n < 1:
        return False, "Error: Board size (n) must be at least 1.", None
    if n > max_board_size:
        return (
            False,
            f"Unsupported size: Max board size is {max_board_size}.",
            None,
        )

    # 3. Check start square bounds
    if not (0 <= r < n and 0 <= c < n):
        return (
            False,
            f"Error: Start square must be between 0 and {n - 1}.",
            None,
        )

    # 4. Knight's Tour mathematical existence rules
    if n in (2, 3, 4):
        return (
            False,
            f"No tour exists for n = {n}. Try n >= 5 (or n = 1).",
            None,
        )

    if closed:
        if n % 2 != 0 or n < 6:
            return (
                False,
                f"No closed tour exists for n = {n}. Closed tours need an even n >= 6.",
                None,
            )
    else:
        # On 5x5, open tour only exists if start square has corner color (r + c is even)
        if n == 5 and (r + c) % 2 != 0:
            return (
                False,
                "For n = 5, start must be a corner-colored square (row + col must be even, e.g. (0,0) or (2,2)).",
                None,
            )

    if n == 1:
        return True, "Note: 1x1 board is a trivial tour.", (n, r, c)

    return True, "", (n, r, c)