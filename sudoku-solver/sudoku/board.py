"""The Sudoku grid: the constraint model the search works on."""

from itertools import product

SIZE = 9
BOX = 3
DIGITS = frozenset(range(1, 10))
EMPTY = 0

ALL_CELLS = tuple(product(range(SIZE), repeat=2))


def _peers_of(row, col):
    """Every cell constrained to differ from (row, col): its row, column and box."""
    group = set()
    for i in range(SIZE):
        group.add((row, i))
        group.add((i, col))
    top, left = row - row % BOX, col - col % BOX
    for dr, dc in product(range(BOX), repeat=2):
        group.add((top + dr, left + dc))
    group.discard((row, col))
    return frozenset(group)


PEERS = {cell: _peers_of(*cell) for cell in ALL_CELLS}


class Board:
    def __init__(self, cells):
        self.cells = [list(row) for row in cells]

    @classmethod
    def empty(cls):
        return cls([[EMPTY] * SIZE for _ in range(SIZE)])

    @classmethod
    def from_string(cls, text):
        digits = [ch for ch in text if ch.isdigit() or ch in "._"]
        if len(digits) != SIZE * SIZE:
            raise ValueError(f"81 cases attendues, {len(digits)} fournies")
        values = [EMPTY if ch in "._0" else int(ch) for ch in digits]
        return cls([values[i:i + SIZE] for i in range(0, len(values), SIZE)])

    def copy(self):
        return Board(self.cells)

    def value(self, cell):
        row, col = cell
        return self.cells[row][col]

    def place(self, cell, digit):
        row, col = cell
        self.cells[row][col] = digit

    def clear(self, cell):
        self.place(cell, EMPTY)

    def empty_cells(self):
        return [cell for cell in ALL_CELLS if self.value(cell) == EMPTY]

    def candidates(self, cell):
        """Digits still allowed in cell, i.e. its remaining domain."""
        taken = {self.value(peer) for peer in PEERS[cell]}
        return DIGITS - taken

    def given_cells(self):
        return frozenset(cell for cell in ALL_CELLS if self.value(cell) != EMPTY)

    def is_solved(self):
        return not self.empty_cells()

    def is_consistent(self):
        for cell in ALL_CELLS:
            digit = self.value(cell)
            if digit and any(self.value(peer) == digit for peer in PEERS[cell]):
                return False
        return True

    def to_string(self):
        return "".join(str(self.value(cell)) for cell in ALL_CELLS)
