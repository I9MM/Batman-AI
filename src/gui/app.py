"""Interactive graphical user interface for Knight's Tour Problem Solver.

Owned by Member 4 (GUI & Visualisation Lead).
Uses standard Tkinter to visualize chessboard traversal, step-by-step knight moves,
and performance metrics without blocking the UI thread.
"""

import threading
import time
import tkinter as tk
from tkinter import ttk, messagebox
from typing import List, Tuple, Optional

from src.board import check_tour_feasibility, is_valid_position, is_valid_tour
from src.result import Result
import src.backtracking as backtracking
import src.ga as ga
import src.ma as ma


class KnightsTourApp(tk.Tk):
    """Main application window for Knight's Tour visualisation."""

    def __init__(self) -> None:
        super().__init__()
        self.title("Knight's Tour Problem Solver")
        self.geometry("980x720")
        self.minsize(800, 600)

        # Internal state
        self.current_n = 8
        self.current_path: List[Tuple[int, int]] = []
        self.animating = False
        self.stop_animation = False
        self.solving_thread: Optional[threading.Thread] = None

        # Build UI layout
        self._setup_style()
        self._build_sidebar()
        self._build_board_canvas()

        # Initial render
        self.after(100, self._draw_empty_board)

    def _setup_style(self) -> None:
        style = ttk.Style(self)
        style.theme_use("clam")

    def _build_sidebar(self) -> None:
        """Left control sidebar with inputs and metrics."""
        sidebar = ttk.Frame(self, padding="12")
        sidebar.pack(side=tk.LEFT, fill=tk.Y)

        ttk.Label(sidebar, text="Configuration", font=("Segoe UI", 12, "bold")).pack(anchor=tk.W, pady=(0, 10))

        # Board size input
        ttk.Label(sidebar, text="Board Size (n x n):").pack(anchor=tk.W)
        self.size_spin = ttk.Spinbox(sidebar, from_=1, to=30, width=8)
        self.size_spin.set(8)
        self.size_spin.pack(anchor=tk.W, pady=(0, 8))
        self.size_spin.bind("<FocusOut>", lambda e: self._on_size_change())
        self.size_spin.bind("<Return>", lambda e: self._on_size_change())

        # Start coordinates
        ttk.Label(sidebar, text="Start Position (Row, Col):").pack(anchor=tk.W)
        coord_frame = ttk.Frame(sidebar)
        coord_frame.pack(anchor=tk.W, pady=(0, 8))
        self.start_row_spin = ttk.Spinbox(coord_frame, from_=0, to=29, width=4)
        self.start_row_spin.set(0)
        self.start_row_spin.pack(side=tk.LEFT, padx=(0, 4))
        self.start_col_spin = ttk.Spinbox(coord_frame, from_=0, to=29, width=4)
        self.start_col_spin.set(0)
        self.start_col_spin.pack(side=tk.LEFT)

        # Algorithm selection
        ttk.Label(sidebar, text="Algorithm:").pack(anchor=tk.W)
        self.algo_var = tk.StringVar(value="Backtracking (Warnsdorff)")
        self.algo_combo = ttk.Combobox(
            sidebar,
            textvariable=self.algo_var,
            values=[
                "Backtracking (Warnsdorff)",
                "Backtracking (Plain)",
                "Genetic Algorithm (GA)",
                "Memetic Algorithm (MA)",
            ],
            state="readonly",
            width=24,
        )
        self.algo_combo.pack(anchor=tk.W, pady=(0, 8))

        # Closed tour option
        self.closed_var = tk.BooleanVar(value=False)
        self.closed_check = ttk.Checkbutton(sidebar, text="Closed Tour Mode", variable=self.closed_var)
        self.closed_check.pack(anchor=tk.W, pady=(0, 10))

        # Speed slider
        ttk.Label(sidebar, text="Animation Delay (ms):").pack(anchor=tk.W)
        self.speed_slider = ttk.Scale(sidebar, from_=5, to=300, orient=tk.HORIZONTAL)
        self.speed_slider.set(40)
        self.speed_slider.pack(fill=tk.X, pady=(0, 12))

        # Action buttons
        btn_frame = ttk.Frame(sidebar)
        btn_frame.pack(fill=tk.X, pady=(0, 12))
        self.solve_btn = ttk.Button(btn_frame, text="Solve", command=self._start_solve)
        self.solve_btn.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 4))
        self.reset_btn = ttk.Button(btn_frame, text="Clear", command=self._reset_board)
        self.reset_btn.pack(side=tk.RIGHT, fill=tk.X, expand=True)

        ttk.Separator(sidebar, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=10)

        # Results and metrics panel
        ttk.Label(sidebar, text="Run Metrics", font=("Segoe UI", 11, "bold")).pack(anchor=tk.W, pady=(0, 6))

        self.status_lbl = ttk.Label(sidebar, text="Status: Ready", wraplength=200)
        self.status_lbl.pack(anchor=tk.W, pady=2)
        self.time_lbl = ttk.Label(sidebar, text="Time: -")
        self.time_lbl.pack(anchor=tk.W, pady=2)
        self.nodes_lbl = ttk.Label(sidebar, text="Iterations / Nodes: -")
        self.nodes_lbl.pack(anchor=tk.W, pady=2)
        self.coverage_lbl = ttk.Label(sidebar, text="Coverage: -")
        self.coverage_lbl.pack(anchor=tk.W, pady=2)

    def _build_board_canvas(self) -> None:
        """Right pane with scalable chessboard canvas."""
        canvas_container = ttk.Frame(self, padding="10")
        canvas_container.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        self.canvas = tk.Canvas(canvas_container, bg="#ffffff", highlightthickness=1, highlightbackground="#cccccc")
        self.canvas.pack(fill=tk.BOTH, expand=True)
        self.canvas.bind("<Configure>", lambda e: self._redraw())
        self.canvas.bind("<Button-1>", self._on_canvas_click)

    def _on_size_change(self) -> None:
        try:
            val = int(self.size_spin.get())
            if 1 <= val <= 30:
                self.current_n = val
                self._redraw()
        except ValueError:
            pass

    def _on_canvas_click(self, event: tk.Event) -> None:
        """Set start position by clicking on a board cell."""
        if self.animating:
            return

        w = self.canvas.winfo_width()
        h = self.canvas.winfo_height()
        board_px = min(w, h) - 40
        if board_px <= 0 or self.current_n <= 0:
            return

        cell_px = board_px / self.current_n
        offset_x = (w - board_px) / 2
        offset_y = (h - board_px) / 2

        col = int((event.x - offset_x) // cell_px)
        row = int((event.y - offset_y) // cell_px)

        if 0 <= row < self.current_n and 0 <= col < self.current_n:
            self.start_row_spin.set(row)
            self.start_col_spin.set(col)
            self._redraw()

    def _reset_board(self) -> None:
        self.stop_animation = True
        self.animating = False
        self.current_path.clear()
        self.solve_btn.config(state=tk.NORMAL)
        self.status_lbl.config(text="Status: Reset")
        self.time_lbl.config(text="Time: -")
        self.nodes_lbl.config(text="Iterations / Nodes: -")
        self.coverage_lbl.config(text="Coverage: -")
        self._redraw()

    def _draw_empty_board(self) -> None:
        self._redraw()

    def _redraw(self) -> None:
        self.canvas.delete("all")
        w = self.canvas.winfo_width()
        h = self.canvas.winfo_height()
        if w < 50 or h < 50:
            return

        n = self.current_n
        board_px = min(w, h) - 40
        cell_px = board_px / n
        offset_x = (w - board_px) / 2
        offset_y = (h - board_px) / 2

        light_color = "#f0d9b5"
        dark_color = "#b58863"

        # Draw grid
        for r in range(n):
            for c in range(n):
                color = light_color if (r + c) % 2 == 0 else dark_color
                x1 = offset_x + c * cell_px
                y1 = offset_y + r * cell_px
                x2 = x1 + cell_px
                y2 = y1 + cell_px
                self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline="#888888")

        # Highlight start square
        try:
            sr = int(self.start_row_spin.get())
            sc = int(self.start_col_spin.get())
            if 0 <= sr < n and 0 <= sc < n:
                sx1 = offset_x + sc * cell_px
                sy1 = offset_y + sr * cell_px
                self.canvas.create_rectangle(
                    sx1 + 2, sy1 + 2, sx1 + cell_px - 2, sy1 + cell_px - 2,
                    outline="#22c55e", width=3
                )
        except ValueError:
            pass

    def _start_solve(self) -> None:
        if self.animating:
            return

        try:
            n = int(self.size_spin.get())
            sr = int(self.start_row_spin.get())
            sc = int(self.start_col_spin.get())
        except ValueError:
            messagebox.showerror("Invalid Input", "Board size and coordinates must be valid integers.")
            return

        if not (1 <= n <= 30):
            messagebox.showerror("Out of Range", "Board size must be between 1 and 30.")
            return

        if not (0 <= sr < n and 0 <= sc < n):
            messagebox.showerror("Out of Bounds", f"Start position ({sr}, {sc}) is out of bounds for {n}x{n} board.")
            return

        self.current_n = n
        closed = self.closed_var.get()

        feasible, reason = check_tour_feasibility(n, start=(sr, sc), closed=closed)
        if not feasible:
            messagebox.showwarning("Infeasible Tour", reason)
            self.status_lbl.config(text=f"Status: {reason}")
            return

        self.solve_btn.config(state=tk.DISABLED)
        self.status_lbl.config(text="Status: Searching...")
        self.current_path.clear()
        self._redraw()

        algo = self.algo_var.get()

        def worker() -> None:
            if "Warnsdorff" in algo:
                res = backtracking.solve(n=n, start=(sr, sc), mode="warnsdorff", closed=closed, timeout=15.0)
            elif "Plain" in algo:
                res = backtracking.solve(n=n, start=(sr, sc), mode="plain", closed=closed, timeout=10.0)
            elif "Genetic" in algo:
                res = ga.solve(n=n, start=(sr, sc), generations=800)
            else:
                res = ma.solve(n=n, start=(sr, sc), generations=400)

            self.after(0, lambda: self._on_solve_finished(res))

        self.solving_thread = threading.Thread(target=worker, daemon=True)
        self.solving_thread.start()

    def _on_solve_finished(self, res: Result) -> None:
        self.time_lbl.config(text=f"Time: {res.time_taken:.4f}s")
        self.nodes_lbl.config(text=f"Iterations / Nodes: {res.iterations:,}")
        self.coverage_lbl.config(text=f"Coverage: {res.visited_count}/{res.total_squares} ({res.coverage_percentage:.1f}%)")
        self.status_lbl.config(text=f"Status: {res.message}")

        if not res.path:
            self.solve_btn.config(state=tk.NORMAL)
            return

        self.current_path = res.path
        self._animate_path(res.path)

    def _animate_path(self, path: List[Tuple[int, int]]) -> None:
        self.animating = True
        self.stop_animation = False
        n = self.current_n

        w = self.canvas.winfo_width()
        h = self.canvas.winfo_height()
        board_px = min(w, h) - 40
        cell_px = board_px / n
        offset_x = (w - board_px) / 2
        offset_y = (h - board_px) / 2

        delay_ms = int(self.speed_slider.get())

        def step(idx: int) -> None:
            if self.stop_animation or idx >= len(path):
                self.animating = False
                self.solve_btn.config(state=tk.NORMAL)
                return

            curr_r, curr_c = path[idx]
            cx = offset_x + curr_c * cell_px + cell_px / 2
            cy = offset_y + curr_r * cell_px + cell_px / 2

            # Connect line with previous square
            if idx > 0:
                prev_r, prev_c = path[idx - 1]
                px = offset_x + prev_c * cell_px + cell_px / 2
                py = offset_y + prev_r * cell_px + cell_px / 2
                self.canvas.create_line(px, py, cx, cy, fill="#2563eb", width=2)

            # Draw move step badge
            radius = max(min(cell_px * 0.35, 14), 6)
            self.canvas.create_oval(cx - radius, cy - radius, cx + radius, cy + radius, fill="#1d4ed8", outline="#ffffff")
            font_size = max(int(radius * 0.9), 7)
            self.canvas.create_text(cx, cy, text=str(idx + 1), fill="#ffffff", font=("Segoe UI", font_size, "bold"))

            self.after(delay_ms, lambda: step(idx + 1))

        step(0)


def main() -> None:
    app = KnightsTourApp()
    app.mainloop()


if __name__ == "__main__":
    main()
