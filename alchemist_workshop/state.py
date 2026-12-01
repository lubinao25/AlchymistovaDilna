from collections import Counter

from .recipes import CHALLENGES, GRID_SIZE, NAMES, find_recipe


class GameState:
    def __init__(self, challenges=CHALLENGES):
        self.challenges = challenges
        self.index = 0
        self.finished = False
        self.message = ""
        self._load()

    def _load(self):
        challenge = self.challenges[self.index]
        self.inventory = Counter(dict(challenge.stock))
        self.board = {}
        self.selected = None
        self.message = f"Vyrob: {NAMES[challenge.target]}"

    @property
    def target(self):
        return self.challenges[self.index].target

    def restart(self):
        self.index = 0
        self.finished = False
        self._load()

    def reset_challenge(self):
        self._load()

    def select(self, item):
        if self.inventory[item] <= 0:
            self.message = "Tuto surovinu už nemáš."
            return False
        self.selected = item
        return True

    def place(self, row, col):
        if not (0 <= row < GRID_SIZE and 0 <= col < GRID_SIZE):
            self.message = "Mimo mřížku."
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
        return True

    def remove(self, row, col):
        item = self.board.pop((row, col), None)
        if item is None:
            return False
        self.inventory[item] += 1
        return True

    def clear_board(self):
        for item in self.board.values():
            self.inventory[item] += 1
        self.board.clear()

    def craft(self):
        found = find_recipe(self.board)
        if found is None:
            self.message = "Žádný recept nesedí (řada vedle sebe, vodorovně/svisle)."
            return False
        recipe, cells = found
        for cell in cells:
            del self.board[cell]
        self.inventory[recipe.output] += 1
        if recipe.output == self.target:
            self._advance()
        else:
            self.message = f"Vyrobeno: {NAMES[recipe.output]}"
        return True

    def _advance(self):
        if self.index + 1 >= len(self.challenges):
            self.finished = True
            self.message = "Hotovo! Všechny úkoly splněny. (R = hrát znovu)"
        else:
            self.index += 1
            self._load()
            self.message = "Úkol splněn! " + self.message
