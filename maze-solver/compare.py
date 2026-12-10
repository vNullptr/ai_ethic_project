"""Influence des paramètres du Q-learning, sur les mêmes labyrinthes."""

import sys

from maze.grid import generate, shortest_length
from maze.qlearning import Agent

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROWS, COLS = 15, 21
START, GOAL = (1, 1), (ROWS - 2, COLS - 2)
RUNS, EPISODES = 30, 600

VARIANTS = [
    ("référence", {}),
    ("alpha = 0.1", {"alpha": 0.1}),
    ("alpha = 1.0", {"alpha": 1.0}),
    ("gamma = 0.8", {"gamma": 0.8}),
    ("epsilon fixe 0.3", {"epsilon": 0.3, "decay": 1.0}),
    ("sans exploration", {"epsilon": 0.0, "min_epsilon": 0.0}),
]


def evaluate(params):
    optimal_runs, steps = 0, 0
    for seed in range(RUNS):
        grid = generate(ROWS, COLS, seed=seed)
        agent = Agent(grid, START, GOAL, seed=seed, **params)
        steps += sum(agent.train_episode().steps for _ in range(EPISODES))
        path = agent.path()
        optimal_runs += bool(path) and len(path) - 1 == shortest_length(grid, START, GOAL)
    return optimal_runs, steps / RUNS


def main():
    print(f"{RUNS} labyrinthes {ROWS}x{COLS}, {EPISODES} épisodes chacun")
    print("référence : alpha 0.5, gamma 0.99, epsilon 1.0 -> 0.05\n")
    print(f"  {'variante':<20}{'chemin optimal':>16}{'déplacements':>15}")
    for name, params in VARIANTS:
        optimal, steps = evaluate(params)
        print(f"  {name:<20}{f'{optimal}/{RUNS}':>16}{steps:>15.0f}")


if __name__ == "__main__":
    main()
