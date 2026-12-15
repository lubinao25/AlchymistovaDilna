import random
from collections import Counter

from .recipes import (
    CHALLENGES,
    GRID_SIZE,
    NAMES,
    find_recipe,
    min_moves,
    random_challenge,
)

POINTS_PER_STAR = 100
SLACK = 4  # extra moves on top of the optimal solution when a challenge has no fixed budget


def stars_for(moves, best):
    if moves <= best:
        return 3
    if moves <= best + 2:
        return 2
    return 1


class GameState:
    def __init__(self, challenges=CHALLENGES, rng=None):
        self.challenges = challenges
        self.rng = rng or random.Random()
        self.index = 0
        self.finished = False  # story challenges done; endless mode continues
        self.score = 0
        self.last_stars = None
        self.last_output = None  # item made by the latest successful craft
        self.last_cells = ()  # cells used by the latest successful craft
        self.message = ""
        self.restart_game()

    # --- challenge flow -------------------------------------------------

    def _load(self, carry=False):
        """Load the current challenge.

        carry=False: fresh stock, empty board (new game or retry).
        carry=True:  keep the inventory (leftovers and intermediates) and add the
                     new stock; anything still on the board goes back to stock.
        """
        if self.index < len(self.challenges):
            self.challenge = self.challenges[self.index]
        else:
            self.challenge = random_challenge(self.rng)
        stock = Counter(dict(self.challenge.stock))
        if carry:
            for item in self.board.values():
                self.inventory[item] += 1
            self.inventory.update(stock)
        else:
            self.inventory = stock
        self.board = {}
        self.blocked = set(self.challenge.blocked)
        self.selected = None
        self.best = min_moves(self.target)
        self.budget = self.challenge.moves or self.best + SLACK
        self.moves_used = 0
        self.failed = False
        self.message = f"Vyrob: {NAMES[self.target]}"

    @property
    def target(self):
        return self.challenge.target

    @property
    def endless(self):
        return self.index >= len(self.challenges)

    @property
    def moves_left(self):
        return self.budget - self.moves_used

    def restart_game(self):
        """Start a completely new game (score and progress reset)."""
        self.index = 0
        self.finished = False
        self.score = 0
        self.last_stars = None
        self.last_output = None
        self.last_cells = ()
        self._load()

    def restart(self):
        self.restart_game()

    def reset_challenge(self):
        """Retry the current challenge with its original stock and budget."""
        self.last_output = None
        self.last_cells = ()
        self._load()

    # --- player actions -------------------------------------------------

    def _blocked_now(self):
        if self.failed:
            self.message = "Došly tahy! Stiskni R a zkus to znovu."
            return True
        return False

    def _spend(self):
        self.moves_used += 1
        if self.moves_used >= self.budget:
            self.failed = True
            self.message = "Došly tahy! Stiskni R a zkus to znovu."

    def select(self, item):
        if self._blocked_now():
            return False
        if self.inventory[item] <= 0:
            self.message = "Tuto surovinu už nemáš."
            return False
        self.selected = item
        return True

    def place(self, row, col):
        if self._blocked_now():
            return False
        if not (0 <= row < GRID_SIZE and 0 <= col < GRID_SIZE):
            self.message = "Mimo mřížku."
            return False
        if (row, col) in self.blocked:
            self.message = "Tady je překážka."
            return False
        if (row, col) in self.board:
            self.message = "Políčko je obsazené."
            return False
        if self.selected is None or self.inventory[self.selected] <= 0:
            self.message = "Nejdřív vyber surovinu ze zásob."
            return False
        self.board[(row, col)] = self.selected
        self.inventory[self.selected] -= 1
        if self.inventory[self.selected] <= 0:
            self.selected = None
        self._spend()
        return True

    def remove(self, row, col):
        if self._blocked_now():
            return False
        item = self.board.pop((row, col), None)
        if item is None:
            return False
        self.inventory[item] += 1
        self._spend()
        return True

    def clear_board(self):
        if self._blocked_now():
            return False
        for item in self.board.values():
            self.inventory[item] += 1
        self.board.clear()
        return True

    def craft(self):
        if self._blocked_now():
            return False
        found = find_recipe(self.board)
        if found is None:
            self.message = "Žádný recept nesedí (řada vedle sebe, vodorovně/svisle)."
            return False
        recipe, cells = found
        for cell in cells:
            del self.board[cell]
        self.inventory[recipe.output] += 1
        self.last_output = recipe.output
        self.last_cells = tuple(cells)
        self.moves_used += 1
        if recipe.output == self.target:
            self._complete()
        else:
            self.message = f"Vyrobeno: {NAMES[recipe.output]}"
            if self.moves_used >= self.budget:
                self.failed = True
                self.message = "Došly tahy! Stiskni R a zkus to znovu."
        return True

    def _complete(self):
        stars = stars_for(self.moves_used, self.best)
        self.last_stars = stars
        self.score += stars * POINTS_PER_STAR
        self.index += 1
        story_done = self.index == len(self.challenges)
        if story_done:
            self.finished = True
        self._load(carry=True)  # sets the message to "Vyrob: ..." for the next task
        head = (
            "Příběh dokončen! "
            if story_done
            else f"Úkol splněn! Hvězdy {stars}/3 (+{stars * POINTS_PER_STAR}). "
        )
        self.message = head + self.message
