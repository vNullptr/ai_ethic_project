"""Le labyrinthe : une grille de murs et de passages, et sa génération."""

import random

WALL, FREE = 1, 0


def generate(rows=15, cols=21, loops=0.08, seed=None):
    """Labyrinthe aléatoire (dimensions impaires).

    Un parcours en profondeur creuse un labyrinthe parfait, puis quelques murs
    sont abattus pour créer plusieurs chemins, donc de vrais choix.
    """
    rng = random.Random(seed)
    grid = [[WALL] * cols for _ in range(rows)]
    grid[1][1] = FREE
    stack = [(1, 1)]
    while stack:
        r, c = stack[-1]
        options = [(dr, dc) for dr, dc in ((-2, 0), (2, 0), (0, -2), (0, 2))
                   if 0 < r + dr < rows and 0 < c + dc < cols and grid[r + dr][c + dc] == WALL]
        if not options:
            stack.pop()
            continue
        dr, dc = rng.choice(options)
        grid[r + dr // 2][c + dc // 2] = FREE
        grid[r + dr][c + dc] = FREE
        stack.append((r + dr, c + dc))

    for r in range(1, rows - 1):
        for c in range(1, cols - 1):
            # (r + c) impair : un mur qui sépare deux cellules
            if grid[r][c] == WALL and (r + c) % 2 and rng.random() < loops:
                grid[r][c] = FREE
    return grid


def neighbours(grid, cell):
    r, c = cell
    for nr, nc in ((r - 1, c), (r, c - 1), (r, c + 1), (r + 1, c)):
        if 0 <= nr < len(grid) and 0 <= nc < len(grid[0]) and grid[nr][nc] == FREE:
            yield nr, nc


def shortest_length(grid, start, goal):
    """Longueur optimale (BFS). Sert seulement à vérifier ce que l'agent a appris."""
    frontier, distance = [start], {start: 0}
    for cell in frontier:
        for nxt in neighbours(grid, cell):
            if nxt not in distance:
                distance[nxt] = distance[cell] + 1
                frontier.append(nxt)
    return distance.get(goal)
