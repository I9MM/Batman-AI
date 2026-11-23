"""Graphical User Interface stub for Knight's Tour Solver.

Assigned to: Member 4 (GUI & Visualisation Lead)
"""

import tkinter as tk
from tkinter import ttk


class KnightsTourApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Knight's Tour Solver - GUI")
        self.geometry("500x300")
        self.minsize(400, 200)

        frame = ttk.Frame(self, padding="20")
        frame.pack(fill=tk.BOTH, expand=True)

        title_lbl = ttk.Label(
            frame,
            text="Knight's Tour Visualizer",
            font=("Segoe UI", 14, "bold"),
        )
        title_lbl.pack(pady=(10, 15))

        status_lbl = ttk.Label(
            frame,
            text="GUI module interface stub.\nAssigned to Member 4.",
            justify=tk.CENTER,
            font=("Segoe UI", 10),
        )
        status_lbl.pack(expand=True)


def main() -> None:
    app = KnightsTourApp()
    app.mainloop()


if __name__ == "__main__":
    main()
