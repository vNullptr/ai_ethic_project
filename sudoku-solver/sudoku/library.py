"""Access to the bundled puzzle collection."""

from pathlib import Path

FILE = Path(__file__).resolve().parent.parent / "puzzles" / "classic.txt"


def load():
    """Return [(name, digits)] from the puzzle file."""
    entries = []
    for line in FILE.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            name, digits = line.split("|")
            entries.append((name.strip(), digits.strip()))
    return entries


def clue_count(digits):
    return sum(1 for ch in digits if ch not in "0.")
