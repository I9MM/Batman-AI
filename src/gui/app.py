"""Main Graphical User Interface for the Knight's Tour Solver.

Assigned to: Member 4 (GUI & Visualisation Lead)
"""

import os
import queue
import sys
import threading
from typing import Any, Dict, List, Optional, Tuple
import customtkinter as ctk

# Ensure project root is on sys.path even if run directly
_PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)

from src import backtracking, ga, ma
from src.result import Result
from src.gui.board_canvas import BoardCanvas
from src.gui.compare_panel import ComparePanel
from src.gui.convergence_plot import ConvergencePlot
from src.gui.validator import validate_inputs


ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

ALGORITHMS = [
    "Backtracking (Warnsdorff)",
    "Backtracking (Plain)",
    "Genetic Algorithm (GA)",
    "Memetic Algorithm (MA)",
]


class KnightsTourApp(ctk.CTk):
    """Main application window for visualising Knight's Tour algorithms."""

    def __init__(self) -> None:
        super().__init__()
        self.title("Knight's Tour Solver")
        self.geometry("1140x750")
        self.minsize(940, 630)

        # Animation playback state
        self._current_path: List[Tuple[int, int]] = []
        self._anim_index: int = 0
        self._is_playing: bool = False
        self._anim_job: Optional[str] = None

        # Background solver state
        self._is_solving: bool = False
        self._active_job_id: int = 0
        self._result_queue: queue.Queue[
            Tuple[int, Optional[Result], Optional[str]]
        ] = queue.Queue()
        self._compare_queue: queue.Queue[
            Tuple[
                int,
                Optional[List[Result]],
                Optional[Tuple[int, Tuple[int, int]]],
                Optional[str],
            ]
        ] = queue.Queue()
        self._last_result: Optional[Result] = None

        # Dynamic parameter input widgets
        self._param_entries: Dict[str, Any] = {}

        self._build_layout()

    def _build_layout(self) -> None:
        """Construct the scrollable sidebar controls and tabbed main area."""
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # --- Left Scrollable Sidebar ---
        sidebar = ctk.CTkScrollableFrame(self, width=305, corner_radius=0)
        sidebar.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        title_lbl = ctk.CTkLabel(
            sidebar,
            text="♞ Knight's Tour",
            font=ctk.CTkFont(size=22, weight="bold"),
        )
        title_lbl.pack(pady=(12, 16))

        # --- Board Setup Section ---
        ctk.CTkLabel(sidebar, text="Board Size (n):", anchor="w").pack(
            fill="x", padx=12
        )
        self.size_entry = ctk.CTkEntry(sidebar, placeholder_text="e.g. 8")
        self.size_entry.insert(0, "8")
        self.size_entry.pack(fill="x", padx=12, pady=(4, 10))

        ctk.CTkLabel(
            sidebar, text="Start Square (Row, Col):", anchor="w"
        ).pack(fill="x", padx=12)

        coords_frame = ctk.CTkFrame(sidebar, fg_color="transparent")
        coords_frame.pack(fill="x", padx=12, pady=(4, 10))
        coords_frame.grid_columnconfigure((0, 1), weight=1)

        self.row_entry = ctk.CTkEntry(coords_frame, placeholder_text="Row")
        self.row_entry.insert(0, "0")
        self.row_entry.grid(row=0, column=0, sticky="ew", padx=(0, 5))

        self.col_entry = ctk.CTkEntry(coords_frame, placeholder_text="Col")
        self.col_entry.insert(0, "0")
        self.col_entry.grid(row=0, column=1, sticky="ew", padx=(5, 0))

        self.closed_var = ctk.BooleanVar(value=False)
        self.closed_switch = ctk.CTkSwitch(
            sidebar,
            text="Closed Tour (Backtracking)",
            variable=self.closed_var,
        )
        self.closed_switch.pack(fill="x", padx=12, pady=(0, 10))

        self.update_btn = ctk.CTkButton(
            sidebar,
            text="Update Board",
            fg_color="gray35",
            hover_color="gray45",
            command=self._apply_board_settings,
        )
        self.update_btn.pack(fill="x", padx=12, pady=(0, 16))

        # --- Algorithm & Parameters Section ---
        ctk.CTkLabel(
            sidebar,
            text="Algorithm",
            anchor="w",
            font=ctk.CTkFont(size=14, weight="bold"),
        ).pack(fill="x", padx=12, pady=(2, 4))

        self.algo_var = ctk.StringVar(value=ALGORITHMS[0])
        self.algo_menu = ctk.CTkOptionMenu(
            sidebar,
            values=ALGORITHMS,
            variable=self.algo_var,
            command=self._rebuild_params_panel,
        )
        self.algo_menu.pack(fill="x", padx=12, pady=(0, 10))

        # Container that updates dynamically based on selected algorithm
        self.params_frame = ctk.CTkFrame(sidebar, fg_color=("gray88", "gray18"))
        self.params_frame.pack(fill="x", padx=12, pady=(0, 12))
        self._rebuild_params_panel(ALGORITHMS[0])

        # Solve & Cancel Buttons
        action_frame = ctk.CTkFrame(sidebar, fg_color="transparent")
        action_frame.pack(fill="x", padx=12, pady=(0, 8))
        action_frame.grid_columnconfigure((0, 1), weight=1)

        self.solve_btn = ctk.CTkButton(
            action_frame,
            text="Solve",
            fg_color="#16A34A",
            hover_color="#15803D",
            command=self._start_solve,
        )
        self.solve_btn.grid(row=0, column=0, sticky="ew", padx=(0, 4))

        self.cancel_btn = ctk.CTkButton(
            action_frame,
            text="Cancel",
            fg_color="#DC2626",
            hover_color="#B91C1C",
            state="disabled",
            command=self._cancel_solve,
        )
        self.cancel_btn.grid(row=0, column=1, sticky="ew", padx=(4, 0))

        # Compare All Button
        self.compare_btn = ctk.CTkButton(
            sidebar,
            text="Compare All",
            fg_color="#7C3AED",
            hover_color="#6D28D9",
            command=self._start_compare_all,
        )
        self.compare_btn.pack(fill="x", padx=12, pady=(0, 14))

        # --- Animation Controls Section ---
        ctk.CTkLabel(
            sidebar,
            text="Animation Controls",
            anchor="w",
            font=ctk.CTkFont(size=14, weight="bold"),
        ).pack(fill="x", padx=12, pady=(2, 4))

        self.speed_lbl = ctk.CTkLabel(
            sidebar,
            text="Speed: 70% (192 ms)",
            anchor="w",
            font=ctk.CTkFont(size=12),
        )
        self.speed_lbl.pack(fill="x", padx=12)

        self.speed_slider = ctk.CTkSlider(
            sidebar,
            from_=1,
            to=100,
            number_of_steps=99,
            command=self._on_speed_change,
        )
        self.speed_slider.set(70)
        self.speed_slider.pack(fill="x", padx=12, pady=(4, 10))

        playback_frame = ctk.CTkFrame(sidebar, fg_color="transparent")
        playback_frame.pack(fill="x", padx=12, pady=(0, 8))
        playback_frame.grid_columnconfigure((0, 1), weight=1)

        self.pause_btn = ctk.CTkButton(
            playback_frame,
            text="Pause",
            state="disabled",
            command=self._toggle_pause,
        )
        self.pause_btn.grid(row=0, column=0, sticky="ew", padx=(0, 4))

        self.step_btn = ctk.CTkButton(
            playback_frame,
            text="Step",
            state="disabled",
            command=self._step_once,
        )
        self.step_btn.grid(row=0, column=1, sticky="ew", padx=(4, 0))

        self.reset_btn = ctk.CTkButton(
            sidebar,
            text="Reset Board",
            fg_color="gray35",
            hover_color="gray45",
            command=self._reset_animation,
        )
        self.reset_btn.pack(fill="x", padx=12, pady=(0, 14))

        # --- Compact Results / Metrics Card ---
        ctk.CTkLabel(
            sidebar,
            text="Last Run Metrics",
            anchor="w",
            font=ctk.CTkFont(size=14, weight="bold"),
        ).pack(fill="x", padx=12, pady=(2, 4))

        self.metrics_box = ctk.CTkTextbox(
            sidebar, height=120, font=ctk.CTkFont(family="Consolas", size=11)
        )
        self.metrics_box.pack(fill="x", padx=12, pady=(0, 14))
        self.metrics_box.insert("1.0", "No solver run yet.")
        self.metrics_box.configure(state="disabled")

        # --- Right Area (Tabs: Board, Convergence Plot, Compare All + Status Bar) ---
        main_area = ctk.CTkFrame(self, fg_color="transparent")
        main_area.grid(row=0, column=1, sticky="nsew", padx=(0, 15), pady=10)
        main_area.grid_rowconfigure(0, weight=1)
        main_area.grid_columnconfigure(0, weight=1)

        self.tabview = ctk.CTkTabview(main_area)
        self.tabview.grid(row=0, column=0, sticky="nsew")

        tab_board = self.tabview.add("Board")
        tab_board.grid_rowconfigure(0, weight=1)
        tab_board.grid_columnconfigure(0, weight=1)

        self.board_canvas = BoardCanvas(
            tab_board,
            board_size=8,
            start_square=(0, 0),
            on_square_select=self._on_board_click,
        )
        self.board_canvas.grid(row=0, column=0, sticky="nsew")

        tab_plot = self.tabview.add("Convergence Plot")
        tab_plot.grid_rowconfigure(0, weight=1)
        tab_plot.grid_columnconfigure(0, weight=1)

        self.convergence_plot = ConvergencePlot(tab_plot)
        self.convergence_plot.grid(row=0, column=0, sticky="nsew")

        tab_compare = self.tabview.add("Compare All")
        tab_compare.grid_rowconfigure(0, weight=1)
        tab_compare.grid_columnconfigure(0, weight=1)

        self.compare_panel = ComparePanel(
            tab_compare, on_view_path=self._view_compared_result
        )
        self.compare_panel.grid(row=0, column=0, sticky="nsew")

        self.status_lbl = ctk.CTkLabel(
            main_area,
            text="Ready — Pick board size, start square, and click Solve.",
            anchor="w",
            font=ctk.CTkFont(size=13),
        )
        self.status_lbl.grid(row=1, column=0, sticky="ew", pady=(8, 0))

    # --- Dynamic Parameters Panel ---

    def _add_param_entry(self, key: str, label: str, default: str) -> None:
        """Helper to add a labeled input row inside params_frame."""
        row = ctk.CTkFrame(self.params_frame, fg_color="transparent")
        row.pack(fill="x", padx=10, pady=4)
        ctk.CTkLabel(row, text=label, font=ctk.CTkFont(size=12)).pack(
            side="left"
        )
        entry = ctk.CTkEntry(row, width=90, height=26)
        entry.insert(0, default)
        entry.pack(side="right")
        self._param_entries[key] = entry

    def _add_param_menu(
        self, key: str, label: str, values: List[str], default: str
    ) -> None:
        """Helper to add a labeled dropdown inside params_frame."""
        row = ctk.CTkFrame(self.params_frame, fg_color="transparent")
        row.pack(fill="x", padx=10, pady=4)
        ctk.CTkLabel(row, text=label, font=ctk.CTkFont(size=12)).pack(
            side="left"
        )
        var = ctk.StringVar(value=default)
        menu = ctk.CTkOptionMenu(
            row, values=values, variable=var, width=130, height=26
        )
        menu.pack(side="right")
        self._param_entries[key] = var

    def _rebuild_params_panel(self, algo_name: str) -> None:
        """Rebuild parameter inputs to match the selected algorithm."""
        for widget in self.params_frame.winfo_children():
            widget.destroy()
        self._param_entries.clear()

        ctk.CTkLabel(
            self.params_frame,
            text="Parameters",
            anchor="w",
            font=ctk.CTkFont(size=12, weight="bold"),
        ).pack(fill="x", padx=10, pady=(6, 2))

        if algo_name.startswith("Backtracking"):
            self._add_param_entry("timeout", "Timeout (sec):", "10.0")
            self._add_param_entry("max_nodes", "Max Nodes:", "1000000")
            if "Warnsdorff" in algo_name:
                self._add_param_menu(
                    "tie_breaker",
                    "Tie-breaker:",
                    ["distance_from_center", "secondary_degree", "none"],
                    "distance_from_center",
                )
        else:
            # Shared GA / MA parameters
            self._add_param_entry("population_size", "Population Size:", "100")
            self._add_param_entry("generations", "Max Generations:", "500")
            self._add_param_entry("crossover_rate", "Crossover Rate:", "0.8")
            self._add_param_entry("mutation_rate", "Mutation Rate:", "0.05")
            self._add_param_entry("tournament_size", "Tournament Size:", "5")
            self._add_param_entry("elitism_count", "Elitism Count:", "2")

            if algo_name == "Genetic Algorithm (GA)":
                self._add_param_menu(
                    "crossover_type",
                    "Crossover:",
                    ["two_point", "single_point"],
                    "two_point",
                )
            else:
                self._add_param_entry(
                    "local_search_budget", "LS Budget:", "20"
                )
                self._add_param_menu(
                    "local_search_strategy",
                    "LS Strategy:",
                    ["repair", "hill_climbing", "both"],
                    "repair",
                )
                self._add_param_menu(
                    "learning_mode",
                    "Learning:",
                    ["lamarckian", "baldwinian"],
                    "lamarckian",
                )

        # Bottom padding inside frame
        ctk.CTkFrame(
            self.params_frame, height=4, fg_color="transparent"
        ).pack()

    def _parse_algo_params(
        self, algo_name: str
    ) -> Tuple[bool, str, Dict[str, Any]]:
        """Parse and validate algorithm-specific parameter fields."""
        try:
            if algo_name.startswith("Backtracking"):
                timeout = float(self._param_entries["timeout"].get().strip())
                max_nodes = int(self._param_entries["max_nodes"].get().strip())
                if timeout <= 0 or max_nodes < 1:
                    return (
                        False,
                        "Error: Timeout must be > 0 and Max Nodes >= 1.",
                        {},
                    )
                params: Dict[str, Any] = {
                    "mode": "warnsdorff" if "Warnsdorff" in algo_name else "plain",
                    "timeout": timeout,
                    "max_nodes": max_nodes,
                    "closed": self.closed_var.get(),
                    "iterative": True,
                }
                if "tie_breaker" in self._param_entries:
                    params["tie_breaker"] = self._param_entries[
                        "tie_breaker"
                    ].get()
                return True, "", params

            # GA / MA parameters
            pop = int(self._param_entries["population_size"].get().strip())
            gens = int(self._param_entries["generations"].get().strip())
            cx = float(self._param_entries["crossover_rate"].get().strip())
            mut = float(self._param_entries["mutation_rate"].get().strip())
            tourn = int(self._param_entries["tournament_size"].get().strip())
            elite = int(self._param_entries["elitism_count"].get().strip())

            if pop < 2 or gens < 1:
                return (
                    False,
                    "Error: Population must be >= 2 and Generations >= 1.",
                    {},
                )
            if not (0.0 <= cx <= 1.0 and 0.0 <= mut <= 1.0):
                return (
                    False,
                    "Error: Crossover and Mutation rates must be in [0, 1].",
                    {},
                )
            if not (1 <= tourn <= pop):
                return (
                    False,
                    "Error: Tournament Size must be between 1 and Population Size.",
                    {},
                )
            if not (0 <= elite < pop):
                return (
                    False,
                    "Error: Elitism Count must be between 0 and Population - 1.",
                    {},
                )

            params = {
                "population_size": pop,
                "generations": gens,
                "crossover_rate": cx,
                "mutation_rate": mut,
                "tournament_size": tourn,
                "elitism_count": elite,
            }

            if algo_name == "Genetic Algorithm (GA)":
                params["crossover_type"] = self._param_entries[
                    "crossover_type"
                ].get()
            else:
                ls_budget = int(
                    self._param_entries["local_search_budget"].get().strip()
                )
                if ls_budget < 1:
                    return False, "Error: LS Budget must be >= 1.", {}
                params["local_search_budget"] = ls_budget
                params["local_search_strategy"] = self._param_entries[
                    "local_search_strategy"
                ].get()
                params["learning_mode"] = self._param_entries[
                    "learning_mode"
                ].get()

            return True, "", params

        except ValueError:
            return False, "Error: Check that all parameter values are numbers.", {}

    # --- Helpers ---

    def _get_delay_ms(self) -> int:
        """Convert slider value (1..100) into animation delay in milliseconds."""
        speed = self.speed_slider.get()
        return int(600 - (speed - 1) * (585 / 99))

    def _on_speed_change(self, value: float) -> None:
        delay = self._get_delay_ms()
        self.speed_lbl.configure(text=f"Speed: {int(value)}% ({delay} ms)")

    def _set_status(self, message: str, status_type: str = "info") -> None:
        """Update status bar text with color coding."""
        colors = {
            "info": ("gray20", "gray85"),
            "success": "#4ADE80",
            "error": "#F87171",
            "warning": "#FBBF24",
        }
        self.status_lbl.configure(
            text=message, text_color=colors.get(status_type, "gray85")
        )

    def _set_metrics_text(self, text: str) -> None:
        """Display formatted solver metrics in the sidebar textbox."""
        self.metrics_box.configure(state="normal")
        self.metrics_box.delete("1.0", "end")
        self.metrics_box.insert("1.0", text)
        self.metrics_box.configure(state="disabled")

    def _cancel_scheduled_frame(self) -> None:
        if self._anim_job is not None:
            self.after_cancel(self._anim_job)
            self._anim_job = None

    def _set_solving_ui(self, solving: bool) -> None:
        """Enable/disable controls while a background solver thread runs."""
        self._is_solving = solving
        self.solve_btn.configure(state="disabled" if solving else "normal")
        self.compare_btn.configure(state="disabled" if solving else "normal")
        self.update_btn.configure(state="disabled" if solving else "normal")
        self.algo_menu.configure(state="disabled" if solving else "normal")
        self.cancel_btn.configure(state="normal" if solving else "disabled")

    # --- Board Events ---

    def _on_board_click(self, row: int, col: int) -> None:
        """Sync input boxes and stop animation when user clicks a square."""
        if self._is_solving:
            return
        self._stop_playback()
        self.row_entry.delete(0, "end")
        self.row_entry.insert(0, str(row))
        self.col_entry.delete(0, "end")
        self.col_entry.insert(0, str(col))
        self._set_status(f"Start square selected: ({row}, {col})", "info")

    def _apply_board_settings(self) -> None:
        """Validate inputs and refresh the board if valid."""
        algo = self.algo_var.get()
        use_closed = self.closed_var.get() and algo.startswith("Backtracking")

        is_valid, msg, parsed = validate_inputs(
            self.size_entry.get(),
            self.row_entry.get(),
            self.col_entry.get(),
            closed=use_closed,
        )

        if not is_valid or parsed is None:
            self._set_status(msg, "error")
            return

        self._stop_playback()
        n, r, c = parsed
        self.board_canvas.set_board_size(n)
        self.board_canvas.set_start_square(r, c)

        if msg:
            self._set_status(msg, "info")
        else:
            mode = "Closed" if use_closed else "Open"
            self._set_status(
                f"Board updated to {n}x{n} | Start: ({r}, {c}) | Mode: {mode}",
                "success",
            )

    # --- Background Solver Execution ---

    def _start_solve(self) -> None:
        """Validate inputs and launch the selected solver in a background thread."""
        algo = self.algo_var.get()
        closed_requested = self.closed_var.get()

        if closed_requested and not algo.startswith("Backtracking"):
            self._set_status(
                "Closed tour mode is currently supported by Backtracking only. Turn off Closed Tour for GA/MA.",
                "warning",
            )
            return

        is_valid, msg, parsed = validate_inputs(
            self.size_entry.get(),
            self.row_entry.get(),
            self.col_entry.get(),
            closed=closed_requested,
        )
        if not is_valid or parsed is None:
            self._set_status(msg, "error")
            return

        params_ok, param_msg, params = self._parse_algo_params(algo)
        if not params_ok:
            self._set_status(param_msg, "error")
            return

        n, r, c = parsed
        self._stop_playback()
        self.board_canvas.set_board_size(n)
        self.board_canvas.set_start_square(r, c)

        # Prepare background job
        self._active_job_id += 1
        job_id = self._active_job_id
        self._set_solving_ui(True)
        self._set_status(f"Solving {n}x{n} using {algo}...", "info")
        self._set_metrics_text(f"Running {algo}...\nBoard: {n}x{n}\nStart: ({r}, {c})")

        worker = threading.Thread(
            target=self._solver_worker,
            args=(job_id, algo, n, (r, c), params),
            daemon=True,
        )
        worker.start()
        self.after(80, self._poll_solver_queue)

    def _solver_worker(
        self,
        job_id: int,
        algo: str,
        n: int,
        start: Tuple[int, int],
        params: Dict[str, Any],
    ) -> None:
        """Run the chosen solver off the main GUI thread."""
        try:
            if algo.startswith("Backtracking"):
                result = backtracking.solve(n=n, start=start, **params)
            elif algo == "Genetic Algorithm (GA)":
                result = ga.solve(n=n, start=start, **params)
            else:
                result = ma.solve(n=n, start=start, **params)
            self._result_queue.put((job_id, result, None))
        except Exception as exc:
            self._result_queue.put((job_id, None, str(exc)))

    def _poll_solver_queue(self) -> None:
        """Check if the background solver finished without blocking the UI."""
        try:
            job_id, result, error_msg = self._result_queue.get_nowait()
        except queue.Empty:
            if self._is_solving:
                self.after(80, self._poll_solver_queue)
            return

        # Ignore results from cancelled jobs
        if job_id != self._active_job_id:
            if self._is_solving:
                self.after(80, self._poll_solver_queue)
            return

        self._set_solving_ui(False)

        if error_msg is not None:
            self._set_status(f"Solver error: {error_msg}", "error")
            self._set_metrics_text(f"Error:\n{error_msg}")
            return

        if result is None:
            return

        self._last_result = result
        self._set_metrics_text(result.summary())
        self.convergence_plot.update_plot(result)

        if result.path:
            self.tabview.set("Board")
            self.start_animation(result.path)
            if not result.success:
                self._set_status(
                    f"Partial path ({result.visited_count}/{result.total_squares}) — {result.message}",
                    "warning",
                )
        else:
            self._set_status(result.message or "No path returned.", "warning")

    def _cancel_solve(self) -> None:
        """Cancel the current solve/compare operation and immediately unlock the UI."""
        if not self._is_solving:
            return
        self._active_job_id += 1  # Invalidates any in-flight worker result
        self._set_solving_ui(False)
        self._set_status("Operation cancelled by user.", "warning")
        self._set_metrics_text("Operation cancelled.")

    # --- Compare All Mode ---

    def _start_compare_all(self) -> None:
        """Run Backtracking (Warnsdorff), GA, and MA on the same n and start."""
        is_valid, msg, parsed = validate_inputs(
            self.size_entry.get(),
            self.row_entry.get(),
            self.col_entry.get(),
            closed=False,
        )
        if not is_valid or parsed is None:
            self._set_status(msg, "error")
            return

        n, r, c = parsed
        self._stop_playback()
        self.board_canvas.set_board_size(n)
        self.board_canvas.set_start_square(r, c)

        self._active_job_id += 1
        job_id = self._active_job_id
        self._set_solving_ui(True)
        self.tabview.set("Compare All")
        self.compare_panel.show_empty(
            f"Running Backtracking, GA, and MA on {n}x{n} from ({r}, {c})..."
        )
        self._set_status(
            f"Comparing all 3 algorithms on {n}x{n} from ({r}, {c})...", "info"
        )

        worker = threading.Thread(
            target=self._compare_worker,
            args=(job_id, n, (r, c)),
            daemon=True,
        )
        worker.start()
        self.after(80, self._poll_compare_queue)

    def _compare_worker(
        self, job_id: int, n: int, start: Tuple[int, int]
    ) -> None:
        """Execute all three algorithms sequentially off the main GUI thread."""
        try:
            results: List[Result] = []
            solvers = [
                lambda: backtracking.solve(
                    n=n, start=start, mode="warnsdorff", iterative=True
                ),
                lambda: ga.solve(n=n, start=start),
                lambda: ma.solve(n=n, start=start),
            ]
            for run_solver in solvers:
                if job_id != self._active_job_id:
                    return
                results.append(run_solver())

            self._compare_queue.put((job_id, results, (n, start), None))
        except Exception as exc:
            self._compare_queue.put((job_id, None, None, str(exc)))

    def _poll_compare_queue(self) -> None:
        """Check if the Compare All background worker has finished."""
        try:
            job_id, results, meta, error_msg = self._compare_queue.get_nowait()
        except queue.Empty:
            if self._is_solving:
                self.after(80, self._poll_compare_queue)
            return

        if job_id != self._active_job_id:
            if self._is_solving:
                self.after(80, self._poll_compare_queue)
            return

        self._set_solving_ui(False)

        if error_msg is not None:
            self._set_status(f"Comparison error: {error_msg}", "error")
            self.compare_panel.show_empty(f"Error: {error_msg}")
            return

        if results is not None and meta is not None:
            n, start = meta
            self.compare_panel.update_results(results, n, start)
            self._set_status(
                f"Comparison finished on {n}x{n} from {start}. Click 'Animate' to view any path.",
                "success",
            )

    def _view_compared_result(self, result: Result) -> None:
        """Switch to Board tab and animate a selected result from Compare All."""
        self._last_result = result
        self._set_metrics_text(result.summary())
        self.convergence_plot.update_plot(result)
        self.tabview.set("Board")
        if result.path:
            self.start_animation(result.path)

    # --- Animation Playback Engine ---

    def start_animation(self, path: List[Tuple[int, int]]) -> None:
        """Load a path and begin animating it step by step."""
        self._cancel_scheduled_frame()
        if not path:
            return

        self._current_path = list(path)
        self._anim_index = 0
        self._is_playing = True

        self.board_canvas.set_path(self._current_path)
        self.pause_btn.configure(state="normal", text="Pause")
        self.step_btn.configure(state="normal")
        self._set_status(
            f"Animating: step 1 / {len(self._current_path)}", "info"
        )

        if len(self._current_path) > 1:
            self._anim_job = self.after(
                self._get_delay_ms(), self._advance_frame
            )
        else:
            self._finish_animation()

    def _advance_frame(self) -> None:
        """Move the knight one step forward and schedule the next frame."""
        self._anim_job = None
        if not self._is_playing:
            return

        if self._anim_index < len(self._current_path) - 1:
            self._anim_index += 1
            self.board_canvas.set_step(self._anim_index)
            self._set_status(
                f"Animating: step {self._anim_index + 1} / {len(self._current_path)}",
                "info",
            )

        if self._anim_index < len(self._current_path) - 1:
            self._anim_job = self.after(
                self._get_delay_ms(), self._advance_frame
            )
        else:
            self._finish_animation()

    def _finish_animation(self) -> None:
        """Mark playback complete once the final square is reached."""
        self._is_playing = False
        self._cancel_scheduled_frame()
        self.pause_btn.configure(state="disabled", text="Pause")
        self.step_btn.configure(state="disabled")

        if self._last_result and not self._last_result.success:
            self._set_status(
                f"Best partial tour shown: {self._last_result.visited_count}/"
                f"{self._last_result.total_squares} squares ({self._last_result.coverage_percentage:.1f}%).",
                "warning",
            )
        else:
            self._set_status(
                f"Animation finished — {len(self._current_path)} squares visited.",
                "success",
            )

    def _toggle_pause(self) -> None:
        """Pause or resume the active animation."""
        if not self._current_path:
            return

        if self._is_playing:
            self._is_playing = False
            self._cancel_scheduled_frame()
            self.pause_btn.configure(text="Resume")
            self._set_status(
                f"Paused at step {self._anim_index + 1} / {len(self._current_path)}",
                "info",
            )
        else:
            if self._anim_index < len(self._current_path) - 1:
                self._is_playing = True
                self.pause_btn.configure(text="Pause")
                self._anim_job = self.after(
                    self._get_delay_ms(), self._advance_frame
                )

    def _step_once(self) -> None:
        """Pause automatic playback and move exactly one step forward."""
        if not self._current_path:
            return

        if self._is_playing:
            self._is_playing = False
            self._cancel_scheduled_frame()
            self.pause_btn.configure(text="Resume")

        if self._anim_index < len(self._current_path) - 1:
            self._anim_index += 1
            self.board_canvas.set_step(self._anim_index)
            self._set_status(
                f"Stepped to {self._anim_index + 1} / {len(self._current_path)}",
                "info",
            )
            if self._anim_index == len(self._current_path) - 1:
                self._finish_animation()

    def _stop_playback(self) -> None:
        """Stop animation and disable playback buttons."""
        self._is_playing = False
        self._cancel_scheduled_frame()
        self._current_path = []
        self._anim_index = 0
        self.pause_btn.configure(state="disabled", text="Pause")
        self.step_btn.configure(state="disabled")

    def _reset_animation(self) -> None:
        """Clear the path and reset the board back to the start square."""
        if self._is_solving:
            self._cancel_solve()
        self._stop_playback()
        self.board_canvas.clear_path()
        self.convergence_plot.show_empty()
        sr, sc = self.board_canvas.start_square
        self._set_status(f"Board reset | Start: ({sr}, {sc})", "info")


def main() -> None:
    app = KnightsTourApp()
    app.mainloop()


if __name__ == "__main__":
    main()