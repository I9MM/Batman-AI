"""Embedded Matplotlib convergence plot widget for GA and MA solvers."""

import customtkinter as ctk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from src.result import Result


class ConvergencePlot(ctk.CTkFrame):
    """Widget displaying Fitness vs. Generation curve inside the GUI."""

    BG_COLOR = "#242424"
    AXES_BG = "#1B1B1B"
    TEXT_COLOR = "#E5E7EB"
    LINE_COLOR = "#38BDF8"
    TARGET_COLOR = "#4ADE80"
    GRID_COLOR = "#374151"

    def __init__(self, master: ctk.CTkBaseClass, **kwargs) -> None:
        super().__init__(master, fg_color=self.BG_COLOR, **kwargs)

        self.fig = Figure(figsize=(6, 4.5), dpi=100, facecolor=self.BG_COLOR)
        self.ax = self.fig.add_subplot(111)

        self.canvas = FigureCanvasTkAgg(self.fig, master=self)
        self.canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)

        self.show_empty()

    def _style_axes(self) -> None:
        """Apply dark theme styling to the Matplotlib axes."""
        self.ax.set_facecolor(self.AXES_BG)
        self.ax.tick_params(colors=self.TEXT_COLOR, labelsize=9)
        for spine in self.ax.spines.values():
            spine.set_color(self.GRID_COLOR)

    def show_empty(
        self, message: str = "Run GA or MA to view the Fitness vs. Generation plot."
    ) -> None:
        """Display a placeholder message when no evolutionary data is available."""
        self.ax.clear()
        self._style_axes()
        self.ax.text(
            0.5,
            0.5,
            message,
            ha="center",
            va="center",
            color="#9CA3AF",
            fontsize=11,
            transform=self.ax.transAxes,
            wrap=True,
        )
        self.ax.set_xticks([])
        self.ax.set_yticks([])
        self.fig.tight_layout()
        self.canvas.draw()

    def update_plot(self, result: Result) -> None:
        """Render the convergence curve from a solver Result object."""
        history = result.fitness_history
        if not history:
            self.show_empty(
                f"{result.algorithm} does not generate a fitness history curve.\n"
                "Run GA or MA to view convergence."
            )
            return

        self.ax.clear()
        self._style_axes()

        generations = list(range(1, len(history) + 1))
        self.ax.plot(
            generations,
            history,
            color=self.LINE_COLOR,
            linewidth=2.0,
            marker="o" if len(generations) <= 5 else None,
            markersize=5,
            label="Best Fitness",
        )

        # Reference line for a complete tour (n^2 - 1 moves, or n^2 squares if used)
        max_moves = result.board_size * result.board_size - 1
        target = (
            result.board_size * result.board_size
            if max(history) > max_moves
            else max_moves
        )
        self.ax.axhline(
            y=target,
            color=self.TARGET_COLOR,
            linestyle="--",
            linewidth=1.3,
            label=f"Complete Tour Target ({target})",
        )

        self.ax.set_title(
            f"{result.algorithm} Convergence ({result.board_size}x{result.board_size})",
            color=self.TEXT_COLOR,
            fontsize=12,
            fontweight="bold",
            pad=10,
        )
        self.ax.set_xlabel("Generation", color=self.TEXT_COLOR, fontsize=10)
        self.ax.set_ylabel("Best Fitness", color=self.TEXT_COLOR, fontsize=10)
        self.ax.set_ylim(-0.2 if target == 0 else 0, max(1.0, target * 1.08))
        self.ax.grid(True, color=self.GRID_COLOR, linestyle=":", alpha=0.7)

        legend = self.ax.legend(
            loc="lower right",
            facecolor=self.BG_COLOR,
            edgecolor=self.GRID_COLOR,
        )
        for text in legend.get_texts():
            text.set_color(self.TEXT_COLOR)

        self.fig.tight_layout()
        self.canvas.draw()