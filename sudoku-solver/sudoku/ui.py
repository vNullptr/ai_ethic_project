"""Fenêtre de démonstration : la grille, la résolution animée, les métriques."""

import tkinter as tk
from tkinter import font

from .board import EMPTY, SIZE, Board
from .generator import generate
from .library import load
from .solver import MRV, NAIVE, solve

COLOURS = {"given": "#111827", "try": "#15803d", "propagate": "#1d4ed8", "empty": "#d1d5db"}
BACKGROUND = {"normal": "white", "active": "#fef08a"}
NAIVE_LIMIT = 300_000
ANIMATION_MS = 5000
TICKS = 300


class SudokuApp:
    def __init__(self, root):
        self.root = root
        self.catalogue = dict(load())
        self.cells = {}
        self.buttons = []

        root.title("Résolution automatique d'un Sudoku")
        root.configure(bg="white")

        tk.Label(root, text="Recherche en profondeur · heuristique MRV · propagation de contraintes",
                 bg="white", fg="#4b5563").pack(pady=(12, 8))

        self._build_grid(tk.Frame(root, bg="#111827"))
        self._build_buttons(tk.Frame(root, bg="white"))

        self.status = tk.Label(root, text="", bg="white", fg="#111827", justify="left",
                               font=font.Font(family="Consolas", size=10))
        self.status.pack(pady=(4, 14))

        self.load(self.catalogue["facile"], "facile")

    def _build_grid(self, frame):
        frame.pack(padx=20)
        digits = font.Font(family="Consolas", size=20, weight="bold")
        for row in range(SIZE):
            for col in range(SIZE):
                cell = tk.Label(frame, text="", width=2, height=1, font=digits,
                                bg="white", relief="flat")
                cell.grid(row=row, column=col, sticky="nsew",
                          padx=(3 if col % 3 == 0 and col else 1, 1),
                          pady=(3 if row % 3 == 0 and row else 1, 1))
                self.cells[(row, col)] = cell

    def _build_buttons(self, frame):
        frame.pack(pady=14)
        cases = [("facile", lambda: self.load(self.catalogue["facile"], "facile")),
                 ("difficile", lambda: self.load(self.catalogue["difficile"], "difficile")),
                 ("inkala 2012", lambda: self.load(self.catalogue["inkala 2012"], "inkala 2012")),
                 ("aléatoire", self.load_random)]
        for label, command in cases:
            button = tk.Button(frame, text=label, command=command, width=11, relief="groove")
            button.pack(side="left", padx=3)
            self.buttons.append(button)

        self.solve_button = tk.Button(frame, text="Résoudre", command=self.solve, width=13,
                                      relief="groove", font=font.Font(weight="bold"))
        self.solve_button.pack(side="left", padx=(14, 3))
        self.buttons.append(self.solve_button)

    def load(self, digits, label):
        self.board = Board.from_string(digits)
        self.given = self.board.given_cells()
        self.label = label
        self.render(self.board)
        self.status.config(text=f"{label} — {len(self.given)} indices\nprête à être résolue")

    def load_random(self):
        board, clues = generate("difficile")
        self.load(board.to_string(), f"aléatoire — {clues} indices")

    def render(self, board, kinds=None):
        for cell, widget in self.cells.items():
            digit = board.value(cell)
            kind = "given" if cell in self.given else (kinds or {}).get(cell, "try")
            widget.config(text=str(digit) if digit != EMPTY else "",
                          fg=COLOURS[kind] if digit != EMPTY else COLOURS["empty"],
                          bg=BACKGROUND["normal"])

    def solve(self):
        self._enable(False)
        work = self.board.copy()
        events = []
        solved, stats = solve(work, MRV, observer=events.append)
        if not solved:
            self.status.config(text="aucune solution pour cette grille")
            self._enable(True)
            return

        _, naive = solve(self.board.copy(), NAIVE, max_nodes=NAIVE_LIMIT)
        self.replay(events, Board.from_string(self.board.to_string()), {}, 0,
                    max(1, len(events) // TICKS), stats, naive)

    def replay(self, events, board, kinds, index, batch, stats, naive):
        """Rejoue les étapes de la recherche pour les rendre visibles."""
        if index >= len(events):
            self.render(board, kinds)
            self._finish(stats, naive)
            return

        for event in events[index:index + batch]:
            if event.kind == "undo":
                board.clear(event.cell)
                kinds.pop(event.cell, None)
            else:
                board.place(event.cell, event.digit)
                kinds[event.cell] = event.kind

        self.render(board, kinds)
        last = events[min(index + batch, len(events)) - 1]
        self.cells[last.cell].config(bg=BACKGROUND["active"])
        self.status.config(text=f"{self.label} — recherche en cours\n"
                                f"étape {min(index + batch, len(events))} sur {len(events)}")
        self.root.after(max(1, ANIMATION_MS // TICKS), self.replay,
                        events, board, kinds, index + batch, batch, stats, naive)

    def _finish(self, stats, naive):
        gain = ("la propagation a suffi, aucune recherche nécessaire" if stats.nodes == 0
                else f"soit {naive.nodes / stats.nodes:.0f} fois plus de nœuds")
        self.status.config(
            text=f"MRV + propagation : {stats.nodes} nœuds, {stats.backtracks} retours arrière, "
                 f"{stats.propagated} cases déduites, {stats.seconds:.3f} s\n"
                 f"stratégie naïve sur la même grille : {naive.nodes} nœuds — {gain}")
        self._enable(True)

    def _enable(self, active):
        for button in self.buttons:
            button.config(state="normal" if active else "disabled")
        self.root.update()


def run():
    root = tk.Tk()
    SudokuApp(root)
    root.mainloop()
