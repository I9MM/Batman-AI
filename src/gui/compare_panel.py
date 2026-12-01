"""Side-by-side comparison table and convergence overlay for all solvers."""

from typing import Callable, List, Optional, Tuple
import customtkinter as ctk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from src.result import Result


class ComparePanel(ctk.CTkFrame):
    """Displays a side-by-side metrics table and GA vs MA convergence chart."""

    BG_COLOR = "#242424"
    AXES_BG = "#1B1B1B"
    TEXT_COLOR = "#E5E7EB"
    GRID_COLOR = "#374151"
    TARGET_COLOR = "#4ADE80"
    CURVE_COLORS = ["#38BDF8", "#F472B6", "#FBBF24"]

    def __init__(
        self,
        master: ctk.CTkBaseClass,
        on_view_path: Optional[Callable[[Result], None]] = None,
        **kwargs,
    ) -> None:
        super().__init__(master, fg_color=self.BG_COLOR, **kwargs)
        self.on_view_path = on_view_path

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        # Header label
        self.header_lbl = ctk.CTkLabel(
            self,
            text="Compare All Algorithms",
            font=ctk.CTkFont(size=16, weight="bold"),
            anchor="w",
        )
        self.header_lbl.grid(row=0, column=0, sticky="ew", padx=14, pady=(12, 6))

        # Table container
        self.table_frame = ctk.CTkFrame(self, fg_color=("gray88", "gray16"))
        self.table_frame.grid(row=1, column=0, sticky="ew", padx=14, pady=(0, 10))

        # Embedded GA vs MA comparison plot below the table
        plot_container = ctk.CTkFrame(self, fg_color=self.BG_COLOR)
        plot_container.grid(row=2, column=0, sticky="nsew", padx=14, pady=(0, 10))

        self.fig = Figure(figsize=(6, 3.2), dpi=100, facecolor=self.BG_COLOR)
        self.ax = self.fig.add_subplot(111)
        self.canvas = FigureCanvasTkAgg(self.fig, master=plot_container)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

        self.show_empty()

    def _clear_table(self) -> None:
        for widget in self.table_frame.winfo_children():
            widget.destroy()

    def _style_axes(self) -> None:
        self.ax.set_facecolor(self.AXES_BG)
        self.ax.tick_params(colors=self.TEXT_COLOR, labelsize=9)
        for spine in self.ax.spines.values():
            spine.set_color(self.GRID_COLOR)

    def show_empty(
        self,
        message: str = "Click 'Compare All' in the sidebar to benchmark Backtracking, GA, and MA side by side.",
    ) -> None:
        """Show placeholder state before any comparison is run."""
        self.header_lbl.configure(text="Compare All Algorithms")
        self._clear_table()

        ctk.CTkLabel(
            self.table_frame,
            text=message,
            text_color="#9CA3AF",
            font=ctk.CTkFont(size=13),
        ).pack(pady=18, padx=12)

        self.ax.clear()
        self._style_axes()
        self.ax.text(
            0.5,
            0.5,
            "GA vs MA convergence curves will appear here.",
            ha="center",
            va="center",
            color="#9CA3AF",
            fontsize=10,
            transform=self.ax.transAxes,
        )
        self.ax.set_xticks([])
        self.ax.set_yticks([])
        self.fig.tight_layout()
        self.canvas.draw()

    def update_results(
        self, results: List[Result], n: int, start: Tuple[int, int]
    ) -> None:
        """Populate the comparison table and overlay GA/MA convergence curves."""
        self.header_lbl.configure(
            text=f"Comparison Results — Board {n}x{n} | Start {start}"
        )
        self._clear_table()

        headers = [
            "Algorithm",
            "Status",
            "Coverage",
            "Time (s)",
            "Iterations",
            "Path",
        ]
        col_weights = [3, 1, 2, 1, 1, 1]

        for col_idx, weight in enumerate(col_weights):
            self.table_frame.grid_columnconfigure(col_idx, weight=weight)

        # Header row
        for col_idx, title in enumerate(headers):
            lbl = ctk.CTkLabel(
                self.table_frame,
                text=title,
                font=ctk.CTkFont(size=12, weight="bold"),
                text_color="#93C5FD",
                anchor="w" if col_idx == 0 else "center",
            )
            lbl.grid(row=0, column=col_idx, sticky="ew", padx=10, pady=(8, 6))

        # Data rows
        for row_idx, res in enumerate(results, start=1):
            status_text = "SUCCESS" if res.success else "FAILED"
            status_color = "#4ADE80" if res.success else "#F87171"
            coverage = (
                f"{res.visited_count}/{res.total_squares} "
                f"({res.coverage_percentage:.1f}%)"
            )
            row_values = [
                res.algorithm,
                status_text,
                coverage,
                f"{res.time_taken:.4f}s",
                f"{res.iterations:,}",
            ]

            for col_idx, val in enumerate(row_values):
                lbl = ctk.CTkLabel(
                    self.table_frame,
                    text=val,
                    font=ctk.CTkFont(
                        size=12,
                        weight="bold" if col_idx == 1 else "normal",
                    ),
                    text_color=status_color if col_idx == 1 else "gray90",
                    anchor="w" if col_idx == 0 else "center",
                )
                lbl.grid(row=row_idx, column=col_idx, sticky="ew", padx=10, pady=5)

            view_btn = ctk.CTkButton(
                self.table_frame,
                text="Animate",
                width=74,
                height=26,
                state="normal" if res.path else "disabled",
                command=lambda r=res: self._handle_view(r),
            )
            view_btn.grid(row=row_idx, column=5, padx=10, pady=5)

        self._draw_convergence_comparison(results, n)

    def _handle_view(self, result: Result) -> None:
        if self.on_view_path:
            self.on_view_path(result)

    def _draw_convergence_comparison(
        self, results: List[Result], n: int
    ) -> None:
        """Plot fitness_history of evolutionary solvers (GA, MA) on shared axes."""
        self.ax.clear()
        self._style_axes()

        evo_results = [r for r in results if r.fitness_history]
        if not evo_results:
            self.ax.text(
                0.5,
                0.5,
                "No fitness history recorded by evolutionary solvers.",
                ha="center",
                va="center",
                color="#9CA3AF",
                fontsize=10,
                transform=self.ax.transAxes,
            )
            self.ax.set_xticks([])
            self.ax.set_yticks([])
            self.fig.tight_layout()
            self.canvas.draw()
            return

        max_moves = n * n - 1
        highest_val = max(max(r.fitness_history) for r in evo_results)
        target = n * n if highest_val > max_moves else max_moves

        for idx, res in enumerate(evo_results):
            gens = list(range(1, len(res.fitness_history) + 1))
            color = self.CURVE_COLORS[idx % len(self.CURVE_COLORS)]
            self.ax.plot(
                gens,
                res.fitness_history,
                color=color,
                linewidth=2.0,
                marker="o" if len(gens) <= 5 else None,
                markersize=5,
                label=res.algorithm,
            )

        self.ax.axhline(
            y=target,
            color=self.TARGET_COLOR,
            linestyle="--",
            linewidth=1.2,
            label=f"Target ({target})",
        )

        self.ax.set_title(
            f"Evolutionary Convergence Comparison ({n}x{n})",
            color=self.TEXT_COLOR,
            fontsize=11,
            fontweight="bold",
            pad=8,
        )
        self.ax.set_xlabel("Generation", color=self.TEXT_COLOR, fontsize=9)
        self.ax.set_ylabel("Best Fitness", color=self.TEXT_COLOR, fontsize=9)
        self.ax.set_ylim(-0.2 if target == 0 else 0, max(1.0, target * 1.08))
        self.ax.grid(True, color=self.GRID_COLOR, linestyle=":", alpha=0.7)

        legend = self.ax.legend(
            loc="lower right",
            facecolor=self.BG_COLOR,
            edgecolor=self.GRID_COLOR,
            fontsize=8,
        )
        for text in legend.get_texts():
            text.set_color(self.TEXT_COLOR)

        self.fig.tight_layout()
        self.canvas.draw()