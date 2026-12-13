"""Interactive chessboard canvas with step-by-step path animation."""

import tkinter as tk
from typing import Callable, List, Optional, Tuple


class BoardCanvas(tk.Canvas):
    """Canvas widget that renders an n x n chessboard and animates a knight's path."""

    LIGHT_SQUARE = "#EEEED2"
    DARK_SQUARE = "#769656"
    VISITED_LIGHT = "#D5E6B8"
    VISITED_DARK = "#8EB268"
    START_HIGHLIGHT = "#F6F669"
    CURRENT_HIGHLIGHT = "#F59E0B"
    PATH_LINE_COLOR = "#DC2626"
    CLOSED_LINE_COLOR = "#2563EB"
    STEP_TEXT_COLOR = "#1E293B"
    KNIGHT_COLOR = "#1A1A1A"

    def __init__(
        self,
        master: tk.Misc,
        board_size: int = 8,
        start_square: Tuple[int, int] = (0, 0),
        on_square_select: Optional[Callable[[int, int], None]] = None,
        **kwargs,
    ) -> None:
        super().__init__(
            master,
            bg="#242424",
            highlightthickness=0,
            **kwargs,
        )
        self.board_size = board_size
        self.start_square = start_square
        self.on_square_select = on_square_select

        self.path: List[Tuple[int, int]] = []
        self.current_step: int = -1
        self.is_closed: bool = False
        self.interaction_enabled: bool = True

        self._cell_size: float = 0.0
        self._offset_x: float = 0.0
        self._offset_y: float = 0.0

        self.bind("<Configure>", self._on_resize)
        self.bind("<Button-1>", self._on_click)

    def _square_center(self, r: int, c: int) -> Tuple[float, float]:
        """Return the pixel center (x, y) of square (r, c)."""
        cx = self._offset_x + (c + 0.5) * self._cell_size
        cy = self._offset_y + (r + 0.5) * self._cell_size
        return cx, cy

    def set_board_size(self, n: int) -> None:
        """Update board dimensions, clear any active path, and redraw."""
        self.board_size = n
        self.path = []
        self.current_step = -1
        self.is_closed = False
        r, c = self.start_square
        if r >= n or c >= n:
            self.start_square = (0, 0)
        self.draw_board()

    def set_start_square(self, row: int, col: int) -> None:
        """Update the highlighted start square, clear path, and redraw."""
        if 0 <= row < self.board_size and 0 <= col < self.board_size:
            self.start_square = (row, col)
            self.path = []
            self.current_step = -1
            self.is_closed = False
            self.draw_board()

    def set_path(self, path: List[Tuple[int, int]], closed: bool = False) -> None:
        """Load a tour path and reset animation to the first square (index 0)."""
        self.path = list(path)
        self.current_step = 0 if self.path else -1
        self.is_closed = closed
        if self.path:
            self.start_square = self.path[0]
        self.draw_board()

    def set_step(self, step_index: int) -> None:
        """Display the path up to step_index (0-based)."""
        if not self.path:
            return
        self.current_step = max(0, min(step_index, len(self.path) - 1))
        self.draw_board()

    def clear_path(self) -> None:
        """Remove the current path and keep only the start square."""
        self.path = []
        self.current_step = -1
        self.draw_board()

    def _on_resize(self, _event: tk.Event) -> None:
        self.draw_board()

    def _on_click(self, event: tk.Event) -> None:
        """Convert pixel coordinates (x, y) into board coordinates (row, col)."""
        if not self.interaction_enabled or self._cell_size <= 0:
            return

        col = int((event.x - self._offset_x) // self._cell_size)
        row = int((event.y - self._offset_y) // self._cell_size)

        if 0 <= row < self.board_size and 0 <= col < self.board_size:
            self.start_square = (row, col)
            self.path = []
            self.current_step = -1
            self.draw_board()
            if self.on_square_select:
                self.on_square_select(row, col)

    def draw_board(self) -> None:
        """Render grid, visited tints, path lines, move numbers, and the knight."""
        self.delete("all")

        width = self.winfo_width()
        height = self.winfo_height()
        if width < 20 or height < 20:
            return

        padding = 20
        board_px = min(width, height) - (2 * padding)
        if board_px <= 0:
            return

        self._cell_size = board_px / self.board_size
        self._offset_x = (width - board_px) / 2
        self._offset_y = (height - board_px) / 2

        visible_path = (
            self.path[: self.current_step + 1]
            if self.path and self.current_step >= 0
            else []
        )
        visited_set = set(visible_path)
        current_pos = visible_path[-1] if visible_path else self.start_square

        for r in range(self.board_size):
            for c in range(self.board_size):
                x1 = self._offset_x + c * self._cell_size
                y1 = self._offset_y + r * self._cell_size
                x2 = x1 + self._cell_size
                y2 = y1 + self._cell_size

                if (r, c) == current_pos and visible_path:
                    fill_color = self.CURRENT_HIGHLIGHT
                elif (r, c) == self.start_square:
                    fill_color = self.START_HIGHLIGHT
                elif (r, c) in visited_set:
                    fill_color = (
                        self.VISITED_LIGHT
                        if (r + c) % 2 == 0
                        else self.VISITED_DARK
                    )
                else:
                    fill_color = (
                        self.LIGHT_SQUARE
                        if (r + c) % 2 == 0
                        else self.DARK_SQUARE
                    )

                self.create_rectangle(x1, y1, x2, y2, fill=fill_color, outline="")

        if len(visible_path) > 1:
            line_width = max(1.5, self._cell_size * 0.055)
            dot_radius = max(2.0, self._cell_size * 0.075)

            for i in range(len(visible_path) - 1):
                x1, y1 = self._square_center(*visible_path[i])
                x2, y2 = self._square_center(*visible_path[i + 1])
                self.create_line(
                    x1,
                    y1,
                    x2,
                    y2,
                    fill=self.PATH_LINE_COLOR,
                    width=line_width,
                    capstyle=tk.ROUND,
                )
            if self.is_closed and self.current_step == len(self.path) - 1:
                lx, ly = self._square_center(*visible_path[-1])
                sx, sy = self._square_center(*visible_path[0])
                self.create_line(
                    lx,
                    ly,
                    sx,
                    sy,
                    fill=self.CLOSED_LINE_COLOR,
                    width=max(2.0, line_width * 1.2),
                    dash=(6, 4),
                    capstyle=tk.ROUND,
                )
            for r, c in visible_path[:-1]:
                cx, cy = self._square_center(r, c)
                self.create_oval(
                    cx - dot_radius,
                    cy - dot_radius,
                    cx + dot_radius,
                    cy + dot_radius,
                    fill=self.PATH_LINE_COLOR,
                    outline="",
                )

        if visible_path:
            num_font_size = max(7, int(self._cell_size * 0.22))
            num_pad = max(2, int(self._cell_size * 0.07))
            for idx, (r, c) in enumerate(visible_path, start=1):
                x = self._offset_x + c * self._cell_size + num_pad
                y = self._offset_y + r * self._cell_size + num_pad
                self.create_text(
                    x,
                    y,
                    text=str(idx),
                    anchor="nw",
                    fill=self.STEP_TEXT_COLOR,
                    font=("Segoe UI", num_font_size, "bold"),
                )

        kr, kc = current_pos
        cx, cy = self._square_center(kr, kc)
        knight_font_size = max(10, int(self._cell_size * 0.58))
        self.create_text(
            cx,
            cy,
            text="♞",
            fill=self.KNIGHT_COLOR,
            font=("Segoe UI Symbol", knight_font_size),
        )