"""Depth-first search with backtracking, in two flavours.

NAIVE picks the first empty cell it meets. MRV picks the most constrained cell
and first propagates every forced digit. Same search space, very different tree.
"""

import time
from collections import namedtuple
from dataclasses import dataclass

NAIVE = "naive"
MRV = "mrv"

Event = namedtuple("Event", "kind cell digit depth")


@dataclass
class Stats:
    strategy: str
    nodes: int = 0
    assignments: int = 0
    backtracks: int = 0
    propagated: int = 0
    seconds: float = 0.0
    max_nodes: int | None = None
    aborted: bool = False


def solve(board, strategy=MRV, observer=None, max_nodes=None):
    """Solve board in place. Returns (solved, stats)."""
    stats = Stats(strategy, max_nodes=max_nodes)
    start = time.perf_counter()
    solved = _search(board, stats, observer, strategy, depth=0)
    stats.seconds = time.perf_counter() - start
    return solved, stats


def count_solutions(board, limit=2):
    """Number of solutions, counted up to limit. Used to keep puzzles unique."""
    cell = most_constrained(board)
    if cell is None:
        return 1
    total = 0
    for digit in sorted(board.candidates(cell)):
        board.place(cell, digit)
        total += count_solutions(board, limit - total)
        board.clear(cell)
        if total >= limit:
            break
    return total


def _search(board, stats, observer, strategy, depth):
    if stats.aborted:
        return False

    forced = []
    if strategy == MRV:
        forced = _propagate(board, stats, observer, depth)
        if forced is None:
            return False

    cell = most_constrained(board) if strategy == MRV else _first_empty(board)
    if cell is None:
        return True

    stats.nodes += 1
    if stats.max_nodes is not None and stats.nodes > stats.max_nodes:
        stats.aborted = True
        return False

    for digit in sorted(board.candidates(cell)):
        board.place(cell, digit)
        stats.assignments += 1
        _emit(observer, "try", cell, digit, depth)
        if _search(board, stats, observer, strategy, depth + 1):
            return True
        board.clear(cell)
        stats.backtracks += 1
        _emit(observer, "undo", cell, digit, depth)

    _undo(board, forced, observer, depth)
    return False


def _propagate(board, stats, observer, depth):
    """Fill every cell left with a single candidate. None on contradiction."""
    forced = []
    changed = True
    while changed:
        changed = False
        for cell in board.empty_cells():
            options = board.candidates(cell)
            if not options:
                _undo(board, forced, observer, depth)
                return None
            if len(options) == 1:
                digit = next(iter(options))
                board.place(cell, digit)
                forced.append(cell)
                stats.propagated += 1
                _emit(observer, "propagate", cell, digit, depth)
                changed = True
    return forced


def most_constrained(board):
    """Empty cell with the smallest domain (MRV heuristic)."""
    best, fewest = None, len(board.cells) + 1
    for cell in board.empty_cells():
        size = len(board.candidates(cell))
        if size < fewest:
            best, fewest = cell, size
            if fewest <= 1:
                break
    return best


def _first_empty(board):
    cells = board.empty_cells()
    return cells[0] if cells else None


def _undo(board, cells, observer, depth):
    for cell in reversed(cells):
        digit = board.value(cell)
        board.clear(cell)
        _emit(observer, "undo", cell, digit, depth)


def _emit(observer, kind, cell, digit, depth):
    if observer is not None:
        observer(Event(kind, cell, digit, depth))
