from collections import Counter
from dataclasses import dataclass

GRID_SIZE = 5

NAMES = {
    "herb": "Bylina",
    "water": "Voda",
    "salt": "Sůl",
    "ember": "Žhavé uhlí",
    "tonic": "Tonikum",
    "ash": "Popel",
    "brine": "Solný roztok",
    "elixir": "Elixír",
    "stone": "Kámen mudrců",
}


@dataclass(frozen=True)
class Recipe:
    inputs: tuple
    output: str

    @property
    def counts(self):
        return Counter(self.inputs)


@dataclass(frozen=True)
class Challenge:
    target: str
    stock: tuple  # (item, amount) pairs


RECIPES = (
    Recipe(("herb", "water"), "tonic"),
    Recipe(("ember", "herb"), "ash"),
    Recipe(("water", "salt"), "brine"),
    Recipe(("tonic", "ash", "salt"), "elixir"),
    Recipe(("elixir", "brine"), "stone"),
)

CHALLENGES = (
    Challenge("tonic", (("herb", 2), ("water", 1), ("salt", 1))),
    Challenge("brine", (("herb", 1), ("water", 2), ("salt", 2))),
    Challenge("elixir", (("herb", 2), ("water", 1), ("ember", 1), ("salt", 1))),
    Challenge("stone", (("herb", 2), ("water", 2), ("ember", 1), ("salt", 2))),
)


def segments(size=GRID_SIZE):
    """Yield every straight horizontal/vertical run of cells, any length >= 2."""
    for r in range(size):
        for c in range(size):
            for length in range(2, size + 1):
                if c + length <= size:
                    yield [(r, c + i) for i in range(length)]
                if r + length <= size:
                    yield [(r + i, c) for i in range(length)]


def find_recipe(board, recipes=RECIPES):
    """Return (recipe, cells) for the first matching line of cells, or None.

    board maps (row, col) -> item. Order inside a line is irrelevant.
    """
    for cells in segments():
        if any(cell not in board for cell in cells):
            continue
        counts = Counter(board[cell] for cell in cells)
        for recipe in recipes:
            if recipe.counts == counts:
                return recipe, cells
    return None
