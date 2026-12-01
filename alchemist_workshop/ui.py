import pygame

from .recipes import GRID_SIZE, NAMES, RECIPES
from .state import GameState

WIDTH, HEIGHT = 940, 640
CELL = 88
BOARD_X, BOARD_Y = 30, 110
INV_X = 520
BG = (38, 30, 44)
PANEL = (58, 47, 66)
CELL_COLOR = (80, 68, 92)
TEXT = (240, 230, 210)
GOLD = (230, 190, 90)
COLORS = {
    "herb": (90, 170, 90),
    "water": (70, 140, 220),
    "salt": (220, 220, 225),
    "ember": (230, 110, 50),
    "tonic": (60, 200, 170),
    "ash": (140, 140, 150),
    "brine": (130, 170, 230),
    "elixir": (190, 90, 200),
    "stone": (240, 200, 60),
}


class Button:
    def __init__(self, rect, label, action):
        self.rect = pygame.Rect(rect)
        self.label = label
        self.action = action


class UI:
    def __init__(self, screen, state=None):
        self.screen = screen
        self.state = state or GameState()
        self.font = pygame.font.SysFont("segoeui,arial,dejavusans", 20)
        self.small = pygame.font.SysFont("segoeui,arial,dejavusans", 16)
        self.big = pygame.font.SysFont("segoeui,arial,dejavusans", 30, bold=True)
        s = self.state
        self.buttons = [
            Button((BOARD_X, 570, 140, 40), "Vyrobit [Enter]", lambda: s.craft()),
            Button((BOARD_X + 155, 570, 140, 40), "Vyčistit [C]", lambda: s.clear_board()),
            Button((BOARD_X + 310, 570, 140, 40), "Znovu úkol [R]", self._reset),
        ]

    def _reset(self):
        if self.state.finished:
            self.state.restart()
        else:
            self.state.reset_challenge()

    def inventory_items(self):
        return [(i, n) for i, n in sorted(self.state.inventory.items()) if n > 0]

    def inventory_rect(self, index):
        return pygame.Rect(INV_X + (index % 4) * 100, 130 + (index // 4) * 80, 92, 70)

    def handle_event(self, event):
        s = self.state
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER) and not s.finished:
                s.craft()
            elif event.key == pygame.K_c and not s.finished:
                s.clear_board()
            elif event.key == pygame.K_r:
                self._reset()
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self._click(event.pos)

    def _click(self, pos):
        s = self.state
        for b in self.buttons:
            if b.rect.collidepoint(pos):
                b.action()
                return
        if s.finished:
            return
        for i, (item, _) in enumerate(self.inventory_items()):
            if self.inventory_rect(i).collidepoint(pos):
                s.select(item)
                return
        col, row = (pos[0] - BOARD_X) // CELL, (pos[1] - BOARD_Y) // CELL
        if pos[0] >= BOARD_X and pos[1] >= BOARD_Y and 0 <= row < GRID_SIZE and 0 <= col < GRID_SIZE:
            if (row, col) in s.board:
                s.remove(row, col)
            else:
                s.place(row, col)

    def text(self, label, pos, font=None, color=TEXT):
        self.screen.blit((font or self.font).render(label, True, color), pos)

    def token(self, item, rect, selected=False):
        pygame.draw.rect(self.screen, COLORS[item], rect.inflate(-10, -10), border_radius=10)
        if selected:
            pygame.draw.rect(self.screen, GOLD, rect, 3, border_radius=12)
        label = self.small.render(NAMES[item], True, (20, 20, 20))
        self.screen.blit(label, label.get_rect(center=rect.center))

    def draw(self):
        s = self.state
        self.screen.fill(BG)
        self.text("Alchymistova dílna", (30, 20), self.big, GOLD)
        goal = "Splněno!" if s.finished else f"Úkol {s.index + 1}/{len(s.challenges)}: vyrob {NAMES[s.target]}"
        self.text(goal, (30, 66))
        for r in range(GRID_SIZE):
            for c in range(GRID_SIZE):
                rect = pygame.Rect(BOARD_X + c * CELL, BOARD_Y + r * CELL, CELL, CELL)
                pygame.draw.rect(self.screen, CELL_COLOR, rect.inflate(-4, -4), border_radius=8)
                if (r, c) in s.board:
                    self.token(s.board[(r, c)], rect)
        self.text("Zásoby (klikni a pak na mřížku)", (INV_X, 100))
        for i, (item, n) in enumerate(self.inventory_items()):
            rect = self.inventory_rect(i)
            self.token(item, rect, selected=(item == s.selected))
            self.text(f"x{n}", (rect.right - 30, rect.top + 2), self.small, (20, 20, 20))
        self.text("Recepty", (INV_X, 340))
        for i, rec in enumerate(RECIPES):
            line = " + ".join(NAMES[x] for x in rec.inputs) + f"  →  {NAMES[rec.output]}"
            self.text(line, (INV_X, 372 + i * 28), self.small)
        self.text("Suroviny recept musí ležet v řadě (vodorovně/svisle).", (INV_X, 522), self.small)
        self.text("Klik na obsazené políčko vrátí surovinu.", (INV_X, 544), self.small)
        for b in self.buttons:
            pygame.draw.rect(self.screen, PANEL, b.rect, border_radius=8)
            label = self.small.render(b.label, True, TEXT)
            self.screen.blit(label, label.get_rect(center=b.rect.center))
        self.text(s.message, (BOARD_X, 616), self.small, GOLD)
        pygame.display.flip()
