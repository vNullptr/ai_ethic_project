"""Puzzle generation: build a complete grid, then carve clues out of it."""

import random

from .board import ALL_CELLS, Board
from .solver import count_solutions, most_constrained

CLUES = {"facile": 42, "moyen": 34, "difficile": 28, "diabolique": 24}


def generate(difficulty="moyen", seed=None):
    """Return (board, clues). Removal stops as soon as the solution is no longer unique."""
    rng = random.Random(seed)
    target = CLUES.get(difficulty, 34)
    board = complete_grid(rng)

    clues = len(ALL_CELLS)
    cells = list(ALL_CELLS)
    rng.shuffle(cells)
    for cell in cells:
        if clues <= target:
            break
        digit = board.value(cell)
        board.clear(cell)
        if count_solutions(board.copy()) == 1:
            clues -= 1
        else:
            board.place(cell, digit)
    return board, clues


def complete_grid(rng):
    board = Board.empty()
    _fill(board, rng)
    return board


def _fill(board, rng):
    cell = most_constrained(board)
    if cell is None:
        return True
    options = list(board.candidates(cell))
    rng.shuffle(options)
    for digit in options:
        board.place(cell, digit)
        if _fill(board, rng):
            return True
        board.clear(cell)
    return False
