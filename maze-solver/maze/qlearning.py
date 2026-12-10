"""Q-learning tabulaire : l'agent apprend le chemin par essais et erreurs.

L'agent ne connaît pas le plan. Il se déplace, reçoit une récompense, et corrige
la valeur Q(état, action) de l'action qu'il vient de faire.
"""

import random
from dataclasses import dataclass

from .grid import FREE

ACTIONS = ((-1, 0), (0, 1), (1, 0), (0, -1))   # haut, droite, bas, gauche
GOAL_REWARD, STEP_REWARD, WALL_REWARD = 100.0, -1.0, -5.0


@dataclass
class Episode:
    steps: int
    success: bool


class Agent:
    def __init__(self, grid, start, goal, alpha=0.5, gamma=0.99,
                 epsilon=1.0, decay=0.99, min_epsilon=0.05, max_steps=2000, seed=None):
        self.grid, self.start, self.goal = grid, start, goal
        self.alpha, self.gamma = alpha, gamma
        self.epsilon, self.decay, self.min_epsilon = epsilon, decay, min_epsilon
        self.max_steps = max_steps
        self.rng = random.Random(seed)
        self.q = {(r, c): [0.0] * 4
                  for r, row in enumerate(grid)
                  for c, value in enumerate(row) if value == FREE}

    def step(self, state, action):
        """L'environnement : renvoie (nouvel état, récompense). Un mur bloque."""
        nxt = (state[0] + ACTIONS[action][0], state[1] + ACTIONS[action][1])
        if nxt not in self.q:
            return state, WALL_REWARD
        return nxt, GOAL_REWARD if nxt == self.goal else STEP_REWARD

    def best_action(self, state):
        values = self.q[state]
        best = max(values)
        return self.rng.choice([a for a in range(4) if values[a] == best])

    def choose(self, state):
        """epsilon-greedy : explorer parfois, exploiter le reste du temps."""
        if self.rng.random() < self.epsilon:
            return self.rng.randrange(4)
        return self.best_action(state)

    def train_episode(self):
        state = self.start
        for count in range(1, self.max_steps + 1):
            action = self.choose(state)
            nxt, reward = self.step(state, action)
            future = 0.0 if nxt == self.goal else max(self.q[nxt])
            target = reward + self.gamma * future
            self.q[state][action] += self.alpha * (target - self.q[state][action])
            state = nxt
            if state == self.goal:
                break
        self.epsilon = max(self.min_epsilon, self.epsilon * self.decay)
        return Episode(count, state == self.goal)

    def path(self):
        """Chemin suivi sans exploration. Vide s'il n'atteint pas la sortie."""
        state, path, seen = self.start, [self.start], {self.start}
        while state != self.goal:
            values = self.q[state]
            state, _ = self.step(state, values.index(max(values)))
            if state in seen:
                return []
            seen.add(state)
            path.append(state)
        return path
