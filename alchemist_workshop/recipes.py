import random
from collections import Counter
from dataclasses import dataclass

GRID_SIZE = 5
SPARK = "spark"  # wildcard catalyst: can stand in for any raw ingredient of a recipe

NAMES = {
    "herb": "Bylina",
    "water": "Voda",
    "salt": "Sůl",
    "ember": "Žhavé uhlí",
    "moss": "Mech",
    "spark": "Jiskra",
    "tonic": "Tonikum",
    "ash": "Popel",
    "brine": "Solný roztok",
    "smoke": "Dým",
    "lye": "Louh",
    "crystal": "Křišťál",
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
    blocked: tuple = ()  # cells that cannot be used (rock, puddles, ...)
    moves: int = 0  # move budget; 0 = automatic (minimum + slack)


RECIPES = (
    Recipe(("herb", "water"), "tonic"),
    Recipe(("ember", "herb"), "ash"),
    Recipe(("water", "salt"), "brine"),
    Recipe(("tonic", "ash", "salt"), "elixir"),
    Recipe(("elixir", "brine"), "stone"),
    Recipe(("moss", "ember"), "smoke"),
    Recipe(("smoke", "salt"), "crystal"),
    Recipe(("ash", "water"), "lye"),
)

CHALLENGES = (
    Challenge("tonic", (("herb", 2), ("water", 1), ("salt", 1))),
    Challenge("brine", (("herb", 1), ("water", 2), ("salt", 2)), blocked=((2, 2),)),
    Challenge("smoke", (("moss", 1), ("ember", 1)), blocked=((1, 1), (3, 3))),
    Challenge("lye", (("ember", 1), ("herb", 1), ("water", 1)), blocked=((0, 4), (4, 0))),
    Challenge("crystal", (("moss", 1), ("ember", 1), ("salt", 1), (SPARK, 1)),
              blocked=((2, 0), (2, 1))),
    Challenge("elixir", (("herb", 2), ("water", 1), ("ember", 1), ("salt", 1)),
              blocked=((2, 2), (2, 3))),
    Challenge("stone", (("herb", 2), ("water", 2), ("ember", 1), ("salt", 2)),
              blocked=((1, 2), (2, 2), (3, 2))),
)

OUTPUTS = {r.output for r in RECIPES}
RAW = tuple(sorted({i for r in RECIPES for i in r.inputs} - OUTPUTS))


def _recipe_for(item, recipes=RECIPES):
    for r in recipes:
        if r.output == item:
            return r
    return None


def expand(item, recipes=RECIPES):
    """Return (raw Counter, number of crafts) needed to make item from raw stock."""
    r = _recipe_for(item, recipes)
    if r is None:
        return Counter({item: 1}), 0
    raw, crafts = Counter(), 1
    for part in r.inputs:
        sub_raw, sub_crafts = expand(part, recipes)
        raw.update(sub_raw)
        crafts += sub_crafts
    return raw, crafts


def crafts_needed(item, recipes=RECIPES):
    return expand(item, recipes)[1]


def min_moves(item, recipes=RECIPES):
    """Fewest moves (placements + crafts) that make item.

    Every raw unit is placed once, every intermediate except the final product is
    placed once as an input, and every craft is one move: raw + 2*crafts - 1.
    """
    raw, crafts = expand(item, recipes)
    if crafts == 0:
        return 0
    return sum(raw.values()) + 2 * crafts - 1


def random_challenge(rng=None, recipes=RECIPES):
    """Endless mode: a random target, its exact raw stock, maybe a spark and some rocks."""
    rng = rng or random.Random()
    targets = sorted(OUTPUTS)
    while True:
        target = rng.choice(targets)
        raw, _ = expand(target, recipes)
        if 2 <= sum(raw.values()) <= 9:
            break
    stock = Counter(raw)
    stock[rng.choice(RAW)] += 1  # one spare so the player has a choice
    if rng.random() < 0.5:
        stock[SPARK] += 1
    cells = [(r, c) for r in range(GRID_SIZE) for c in range(GRID_SIZE)]
    blocked = tuple(sorted(rng.sample(cells, rng.randint(0, 3))))
    return Challenge(target, tuple(sorted(stock.items())), blocked=blocked)


def segments(size=GRID_SIZE):
    """Yield every straight horizontal/vertical run of cells, any length >= 2."""
    for r in range(size):
        for c in range(size):
            for length in range(2, size + 1):
                if c + length <= size:
                    yield [(r, c + i) for i in range(length)]
                if r + length <= size:
                    yield [(r + i, c) for i in range(length)]


def _fits(recipe_counts, board_counts):
    """True if the board items match the recipe, with SPARK standing in for missing items."""
    wild = board_counts.get(SPARK, 0)
    for item, n in board_counts.items():
        if item != SPARK and recipe_counts.get(item, 0) < n:
            return False
    deficit = sum(max(0, n - board_counts.get(item, 0)) for item, n in recipe_counts.items())
    return deficit == wild


def find_recipe(board, recipes=RECIPES):
    """Return (recipe, cells) for a line of cells that makes a recipe, or None.

    board maps (row, col) -> item. Order inside a line is irrelevant. Exact matches
    are preferred; a SPARK can only be used when no exact match exists.
    """
    for allow_spark in (False, True):
        for cells in segments():
            if any(cell not in board for cell in cells):
                continue
            counts = Counter(board[cell] for cell in cells)
            if not allow_spark and SPARK in counts:
                continue
            for recipe in recipes:
                if allow_spark:
                    ok = _fits(recipe.counts, counts)
                else:
                    ok = recipe.counts == counts
                if ok:
                    return recipe, cells
    return None
