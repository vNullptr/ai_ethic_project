"""Fenêtre de démonstration : l'agent apprend sous les yeux."""

import tkinter as tk

from .grid import WALL, generate, shortest_length
from .qlearning import Agent

SIZE = 32
ROWS, COLS = 15, 21
START, GOAL = (1, 1), (ROWS - 2, COLS - 2)
EPISODES = 600
BATCH = 4
FRAME_MS = 40
ARROWS = ("↑", "→", "↓", "←")


class MazeApp:
    def __init__(self, root):
        self.root = root
        self.job = None
        root.title("Résolution d'un labyrinthe par Q-learning")
        root.configure(bg="white")

        self.canvas = tk.Canvas(root, width=COLS * SIZE, height=ROWS * SIZE,
                                highlightthickness=0, bg="white")
        self.canvas.pack(padx=20, pady=(20, 10))

        bar = tk.Frame(root, bg="white")
        bar.pack()
        tk.Button(bar, text="Apprendre", width=14, command=self.learn).pack(side="left", padx=3)
        tk.Button(bar, text="Nouveau", width=14, command=self.new).pack(side="left", padx=3)

        self.status = tk.Label(root, bg="white", font=("Consolas", 10))
        self.status.pack(pady=(8, 14))
        self.new()

    def new(self):
        self.stop()
        self.grid = generate(ROWS, COLS)
        self.agent = Agent(self.grid, START, GOAL)
        self.optimal = shortest_length(self.grid, START, GOAL)
        self.draw()
        self.status.config(text="l'agent ne connaît rien : cliquez sur Apprendre")

    def stop(self):
        if self.job:
            self.root.after_cancel(self.job)
            self.job = None

    def learn(self):
        self.stop()
        self.agent = Agent(self.grid, START, GOAL)
        self.train(0)

    def train(self, done):
        for _ in range(BATCH):
            episode = self.agent.train_episode()
        done += BATCH
        path = self.agent.path()
        self.draw(path)
        found = f"chemin appris : {len(path) - 1} pas" if path else "pas encore de chemin"
        self.status.config(text=f"épisode {done}/{EPISODES} · exploration {self.agent.epsilon:.0%} · "
                                f"dernier essai : {episode.steps} pas\n{found} (optimal : {self.optimal})")
        if done < EPISODES:
            self.job = self.root.after(FRAME_MS, self.train, done)
        else:
            self.job = None

    def draw(self, path=()):
        """Plus une case est bleue, plus l'agent la juge proche de la sortie."""
        self.canvas.delete("all")
        on_path = set(path)
        for r, row in enumerate(self.grid):
            for c, value in enumerate(row):
                cell, arrow = (r, c), None
                if value == WALL:
                    colour = "#111827"
                elif cell == START:
                    colour = "#16a34a"
                elif cell == GOAL:
                    colour = "#dc2626"
                else:
                    values = self.agent.q[cell]
                    best = max(values)
                    colour = "white"
                    if best > 0:
                        shade = min(best / 100, 1)
                        colour = f"#{int(255 - 150 * shade):02x}{int(255 - 90 * shade):02x}ff"
                    if cell in on_path:
                        colour = "#facc15"
                    if any(values):
                        arrow = ARROWS[values.index(best)]
                x, y = c * SIZE, r * SIZE
                self.canvas.create_rectangle(x, y, x + SIZE, y + SIZE, fill=colour, outline="")
                if arrow:
                    self.canvas.create_text(x + SIZE / 2, y + SIZE / 2, text=arrow, fill="#111827")


def run():
    root = tk.Tk()
    MazeApp(root)
    root.mainloop()
