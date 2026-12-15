import math
import random

import pygame

from .recipes import GRID_SIZE, NAMES, RECIPES, SPARK, find_recipe
from .state import GameState

WIDTH, HEIGHT = 1000, 720
CELL = 84
BOARD_X, BOARD_Y = 40, 150
RIGHT_X, RIGHT_W = 540, 420
INV_COLS = 5
INV_CELL_W, INV_CELL_H = 78, 70

BG_TOP = (26, 34, 44)
BG_BOTTOM = (10, 13, 20)
CARD = (22, 30, 40)
CARD_EDGE = (58, 76, 92)
CELL_COLOR = (36, 48, 60)
CELL_EDGE = (20, 28, 36)
BLOCK_COLOR = (58, 54, 60)
TEXT = (236, 240, 232)
MUTED = (150, 166, 178)
GOLD = (246, 200, 96)
GREEN = (120, 230, 160)
RED = (240, 110, 100)
BUTTON = (44, 62, 78)
BUTTON_HOVER = (66, 92, 112)
COLORS = {
    "herb": (96, 186, 110),
    "water": (84, 150, 230),
    "salt": (226, 232, 240),
    "ember": (240, 124, 60),
    "moss": (130, 176, 84),
    "spark": (255, 226, 110),
    "tonic": (70, 208, 180),
    "ash": (150, 150, 162),
    "brine": (140, 180, 240),
    "smoke": (120, 124, 146),
    "lye": (214, 206, 110),
    "crystal": (160, 226, 255),
    "elixir": (200, 100, 220),
    "stone": (246, 204, 70),
}

HELP_LINES = [
    "Jak hrát",
    "",
    "Polož suroviny na mřížku a vyrob zadaný předmět.",
    "• Suroviny receptu polož vedle sebe v řadě (vodorovně nebo svisle), pořadí je jedno.",
    "• Když je na mřížce správná kombinace, políčka se rozsvítí zeleně – stiskni Enter.",
    "• Každé položení, odebrání i výroba stojí tah. Tahů je omezený počet!",
    "• Čím méně tahů, tím víc hvězdiček (3 = optimální postup).",
    "• Jiskra je katalyzátor: nahradí libovolnou surovinu v receptu.",
    "• Šedé kameny jsou překážky, na ty nejde nic položit.",
    "• Meziprodukty se vrací do zásob a zbylé suroviny zůstanou do dalšího úkolu.",
    "• Po všech úkolech přichází Nekonečná zkouška s náhodnými úkoly.",
    "",
    "Klávesy:  Enter vyrobit   C vyčistit   R znovu úkol   N nová hra   H nápověda",
    "",
    "Klikni nebo stiskni libovolnou klávesu pro pokračování.",
]


def mix(a, b, t):
    return tuple(int(x + (y - x) * t) for x, y in zip(a, b))


def star_points(center, radius, inner=0.45, points=5):
    cx, cy = center
    out = []
    for i in range(points * 2):
        angle = -math.pi / 2 + i * math.pi / points
        r = radius if i % 2 == 0 else radius * inner
        out.append((cx + r * math.cos(angle), cy + r * math.sin(angle)))
    return out


def draw_star(surface, center, radius, color, inner=0.45, points=5):
    pygame.draw.polygon(surface, color, star_points(center, radius, inner, points))


def draw_icon(surface, item, c, r):
    """Each raw ingredient and product gets its own shape, so the board reads at a glance."""
    x, y = c
    base = COLORS[item]
    light = mix(base, (255, 255, 255), 0.45)
    dark = mix(base, (0, 0, 0), 0.4)
    if item == "herb":
        pts = [(x - r, y + r * 0.8), (x - r * 0.3, y - r * 0.9), (x + r, y - r * 0.6), (x + r * 0.2, y + r * 0.9)]
        pygame.draw.polygon(surface, light, pts)
        pygame.draw.line(surface, dark, (x - r * 0.8, y + r * 0.8), (x + r * 0.6, y - r * 0.4), 2)
    elif item == "water":
        pygame.draw.polygon(surface, light, [(x, y - r), (x - r * 0.75, y + r * 0.2), (x + r * 0.75, y + r * 0.2)])
        pygame.draw.circle(surface, light, (x, int(y + r * 0.3)), int(r * 0.7))
    elif item == "salt":
        pygame.draw.polygon(surface, light, [(x, y - r), (x + r, y), (x, y + r), (x - r, y)])
        pygame.draw.line(surface, dark, (x - r * 0.5, y), (x + r * 0.5, y), 2)
    elif item == "ember":
        pygame.draw.circle(surface, base, (x, int(y + r * 0.2)), int(r * 0.75))
        pygame.draw.polygon(surface, light, [(x - r * 0.6, y - r * 0.1), (x - r * 0.1, y - r), (x + r * 0.1, y - r * 0.2),
                                              (x + r * 0.4, y - r * 1.05), (x + r * 0.6, y - r * 0.1)])
    elif item == "moss":
        for dx, dy in ((-0.45, 0.1), (0.45, 0.1), (0, -0.45)):
            pygame.draw.circle(surface, light, (int(x + dx * r), int(y + dy * r)), int(r * 0.55))
    elif item == "tonic" or item == "brine":
        pygame.draw.rect(surface, light, (x - r * 0.25, y - r, r * 0.5, r * 0.7), border_radius=2)
        pygame.draw.circle(surface, base, (x, int(y + r * 0.3)), int(r * 0.75))
        pygame.draw.circle(surface, light, (int(x - r * 0.2), int(y + r * 0.1)), int(r * 0.2))
    elif item == "ash":
        for dx, dy in ((-0.5, -0.3), (0.2, -0.6), (0.5, 0.2), (-0.2, 0.4), (0.1, 0.0)):
            pygame.draw.circle(surface, light, (int(x + dx * r), int(y + dy * r)), max(2, int(r * 0.22)))
    elif item == "smoke":
        for dx, dy in ((-0.4, 0.3), (0.3, 0.2), (0, -0.4)):
            pygame.draw.circle(surface, light, (int(x + dx * r), int(y + dy * r)), int(r * 0.5))
    elif item == "lye":
        pygame.draw.polygon(surface, light, [(x - r, y - r * 0.8), (x + r, y - r * 0.8), (x, y + r)])
        pygame.draw.circle(surface, dark, (x, int(y - r * 0.3)), max(2, int(r * 0.2)))
    elif item == "crystal":
        pts = [(x + r * math.cos(math.pi / 3 * i), y + r * math.sin(math.pi / 3 * i)) for i in range(6)]
        pygame.draw.polygon(surface, light, pts)
        pygame.draw.polygon(surface, dark, pts, 2)
    elif item == "elixir":
        draw_star(surface, (x, y), r, light, inner=0.5)
    elif item == "stone":
        pts = [(x + r * math.cos(-math.pi / 2 + 2 * math.pi / 5 * i), y + r * math.sin(-math.pi / 2 + 2 * math.pi / 5 * i)) for i in range(5)]
        pygame.draw.polygon(surface, light, pts)
        pygame.draw.polygon(surface, dark, pts, 2)
    elif item == SPARK:
        draw_star(surface, (x, y), r, light, inner=0.3, points=4)
    else:
        pygame.draw.circle(surface, light, (x, y), r)


class Button:
    def __init__(self, rect, label, action):
        self.rect = pygame.Rect(rect)
        self.label = label
        self.action = action


class UI:
    def __init__(self, screen, state=None, show_help=True):
        self.screen = screen
        self.state = state or GameState()
        self.show_help = show_help
        self.flash_until = 0
        self.shake_until = 0
        self.particles = []  # dicts: x, y, vx, vy, born, life, color
        self.floats = []  # dicts: text, x, y, born, color
        self.rng = random.Random()
        self.font = pygame.font.SysFont("segoeui,arial,dejavusans", 20)
        self.small = pygame.font.SysFont("segoeui,arial,dejavusans", 16)
        self.tiny = pygame.font.SysFont("segoeui,arial,dejavusans", 13)
        self.big = pygame.font.SysFont("georgia,timesnewroman,dejavuserif", 34, bold=True)
        self.title = pygame.font.SysFont("georgia,timesnewroman,dejavuserif", 22)
        self.bg = self._make_background()
        self.buttons = [
            Button((BOARD_X, 602, 150, 42), "Vyrobit  [Enter]", self._craft),
            Button((BOARD_X + 165, 602, 150, 42), "Vyčistit  [C]", self.state.clear_board),
            Button((BOARD_X + 330, 602, 150, 42), "Znovu  [R]", self._reset),
        ]

    # --- helpers --------------------------------------------------------

    def _make_background(self):
        surf = pygame.Surface((WIDTH, HEIGHT))
        for y in range(HEIGHT):
            pygame.draw.line(surf, mix(BG_TOP, BG_BOTTOM, y / HEIGHT), (0, y), (WIDTH, y))
        return surf

    def _craft(self):
        s = self.state
        now = pygame.time.get_ticks()
        if s.craft():
            self.flash_until = now + 500
            cx = BOARD_X + sum(c for _, c in s.last_cells) * CELL / len(s.last_cells) + CELL / 2
            cy = BOARD_Y + sum(r for r, _ in s.last_cells) * CELL / len(s.last_cells) + CELL / 2
            color = COLORS[s.last_output]
            for _ in range(28):
                ang = self.rng.uniform(0, math.tau)
                speed = self.rng.uniform(60, 220)
                self.particles.append({"x": cx, "y": cy, "vx": math.cos(ang) * speed,
                                       "vy": math.sin(ang) * speed - 80, "born": now,
                                       "life": self.rng.uniform(500, 900), "color": color})
            self.floats.append({"text": f"+ {NAMES[s.last_output]}", "x": cx, "y": cy,
                                "born": now, "color": color})
        elif s.message.startswith("Žádný"):
            self.shake_until = now + 320

    def _reset(self):
        self.state.reset_challenge()

    def new_game(self):
        self.state.restart_game()

    def inventory_items(self):
        return [(i, n) for i, n in sorted(self.state.inventory.items()) if n > 0]

    def inventory_rect(self, index):
        col, row = index % INV_COLS, index // INV_COLS
        return pygame.Rect(RIGHT_X + 16 + col * (INV_CELL_W + 6), 168 + row * (INV_CELL_H + 6),
                           INV_CELL_W, INV_CELL_H)

    # --- input ----------------------------------------------------------

    def handle_event(self, event):
        if self.show_help:
            if event.type == pygame.KEYDOWN and event.key == pygame.K_h:
                self.show_help = False
            elif event.type in (pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN):
                self.show_help = False
            return
        s = self.state
        if event.type == pygame.KEYDOWN:
            if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                self._craft()
            elif event.key == pygame.K_c:
                s.clear_board()
            elif event.key == pygame.K_r:
                self._reset()
            elif event.key == pygame.K_n:
                self.new_game()
            elif event.key == pygame.K_h:
                self.show_help = True
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self._click(event.pos)

    def _click(self, pos):
        s = self.state
        for b in self.buttons:
            if b.rect.collidepoint(pos):
                b.action()
                return
        for i, (item, _) in enumerate(self.inventory_items()):
            if self.inventory_rect(i).collidepoint(pos):
                s.select(item)
                return
        cell = self._cell_at(pos)
        if cell is None:
            return
        if cell in s.board:
            s.remove(*cell)
        elif not s.place(*cell):
            self.shake_until = pygame.time.get_ticks() + 200

    def _cell_at(self, pos):
        if pos[0] < BOARD_X or pos[1] < BOARD_Y:
            return None
        col, row = (pos[0] - BOARD_X) // CELL, (pos[1] - BOARD_Y) // CELL
        if 0 <= row < GRID_SIZE and 0 <= col < GRID_SIZE:
            return (row, col)
        return None

    # --- drawing --------------------------------------------------------

    def text(self, label, pos, font=None, color=TEXT, align="left"):
        surf = (font or self.font).render(label, True, color)
        rect = surf.get_rect()
        if align == "right":
            rect.topright = pos
        elif align == "center":
            rect.midtop = pos
        else:
            rect.topleft = pos
        self.screen.blit(surf, rect)

    def card(self, rect, title=None):
        pygame.draw.rect(self.screen, CARD, rect, border_radius=16)
        pygame.draw.rect(self.screen, CARD_EDGE, rect, 1, border_radius=16)
        if title:
            self.text(title, (rect.left + 16, rect.top + 12), self.small, MUTED)

    def token(self, item, rect, selected=False, hovered=False, count=None, label=True):
        base = COLORS[item]
        body = rect.inflate(-10, -10)
        pygame.draw.rect(self.screen, mix(base, (0, 0, 0), 0.6), body.move(0, 4), border_radius=14)
        pygame.draw.rect(self.screen, mix(base, (0, 0, 0), 0.15), body, border_radius=14)
        pygame.draw.rect(self.screen, mix(base, (255, 255, 255), 0.18),
                         pygame.Rect(body.x + 4, body.y + 4, body.w - 8, body.h // 2), border_radius=10)
        if label:
            draw_icon(self.screen, item, (body.centerx, body.top + body.h * 0.42), min(body.w, body.h) * 0.22)
            name = self.tiny.render(NAMES[item], True, (20, 24, 28))
            self.screen.blit(name, name.get_rect(center=(body.centerx, body.bottom - 13)))
        else:
            draw_icon(self.screen, item, body.center, min(body.w, body.h) * 0.3)
        if hovered and not selected:
            pygame.draw.rect(self.screen, (255, 255, 255), body, 2, border_radius=14)
        if selected:
            pygame.draw.rect(self.screen, GOLD, rect, 3, border_radius=16)
        if count is not None:
            badge = self.tiny.render(f"×{count}", True, (20, 24, 28))
            box = badge.get_rect(topright=(body.right - 3, body.top + 3)).inflate(10, 4)
            pygame.draw.rect(self.screen, (246, 240, 226), box, border_radius=8)
            self.screen.blit(badge, badge.get_rect(center=box.center))

    def draw_board(self, mouse, now):
        s = self.state
        shake = math.sin(now / 25) * 6 if now < self.shake_until else 0
        ox = int(shake)
        frame = pygame.Rect(BOARD_X - 10 + ox, BOARD_Y - 10, GRID_SIZE * CELL + 20, GRID_SIZE * CELL + 20)
        pygame.draw.rect(self.screen, (14, 20, 28), frame.move(0, 6), border_radius=18)
        pygame.draw.rect(self.screen, (30, 42, 54), frame, border_radius=18)
        pygame.draw.rect(self.screen, CARD_EDGE, frame, 2, border_radius=18)
        hover_cell = self._cell_at(mouse)
        match = find_recipe(s.board)
        match_cells = set(match[1]) if match else set()
        for r in range(GRID_SIZE):
            for c in range(GRID_SIZE):
                cell = (r, c)
                rect = pygame.Rect(BOARD_X + c * CELL + ox, BOARD_Y + r * CELL, CELL, CELL)
                inner = rect.inflate(-8, -8)
                if cell in s.blocked:
                    pygame.draw.rect(self.screen, CELL_EDGE, inner.move(0, 3), border_radius=12)
                    pygame.draw.rect(self.screen, BLOCK_COLOR, inner, border_radius=12)
                    for k in range(-2, 3):
                        x0 = inner.left + 12 + k * 14
                        pygame.draw.line(self.screen, (84, 80, 88), (x0, inner.bottom - 10), (x0 + 22, inner.top + 10), 2)
                    continue
                pygame.draw.rect(self.screen, CELL_EDGE, inner.move(0, 3), border_radius=12)
                pygame.draw.rect(self.screen, CELL_COLOR, inner, border_radius=12)
                if cell in s.board:
                    self.token(s.board[cell], rect)
                elif hover_cell == cell and s.selected is not None and not s.failed:
                    pygame.draw.rect(self.screen, GOLD, inner, 2, border_radius=12)
                if cell in match_cells:
                    glow = 3 + int(2 * (1 + math.sin(now / 180)))
                    pygame.draw.rect(self.screen, GREEN, inner, glow, border_radius=12)
        if now < self.flash_until:
            pygame.draw.rect(self.screen, GREEN, frame, 3, border_radius=18)

    def draw_effects(self, now):
        alive = []
        for p in self.particles:
            age = now - p["born"]
            if age > p["life"]:
                continue
            t = age / 1000
            x = p["x"] + p["vx"] * t
            y = p["y"] + p["vy"] * t + 260 * t * t  # gravity
            fade = 1 - age / p["life"]
            color = mix(p["color"], (20, 24, 30), 1 - fade)
            pygame.draw.circle(self.screen, color, (int(x), int(y)), max(2, int(6 * fade)))
            alive.append(p)
        self.particles = alive
        still = []
        for f in self.floats:
            age = now - f["born"]
            if age > 1100:
                continue
            fade = 1 - age / 1100
            surf = self.font.render(f["text"], True, f["color"])
            surf.set_alpha(int(255 * fade))
            self.screen.blit(surf, surf.get_rect(center=(f["x"], f["y"] - age * 0.06)))
            still.append(f)
        self.floats = still

    def draw_buttons(self, mouse):
        for b in self.buttons:
            hovered = b.rect.collidepoint(mouse)
            pygame.draw.rect(self.screen, BUTTON_HOVER if hovered else BUTTON, b.rect, border_radius=12)
            label = self.small.render(b.label, True, TEXT)
            self.screen.blit(label, label.get_rect(center=b.rect.center))

    def draw_help(self):
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((6, 10, 16, 215))
        self.screen.blit(overlay, (0, 0))
        panel = pygame.Rect(90, 70, WIDTH - 180, 540)
        pygame.draw.rect(self.screen, CARD, panel, border_radius=18)
        pygame.draw.rect(self.screen, GOLD, panel, 2, border_radius=18)
        y = panel.top + 26
        for i, line in enumerate(HELP_LINES):
            if i == 0:
                self.text(line, (panel.left + 34, y), self.big, GOLD)
                y += 58
            elif line:
                self.text(line, (panel.left + 34, y), self.small, TEXT)
                y += 28
            else:
                y += 12

    def draw(self):
        s = self.state
        now = pygame.time.get_ticks()
        mouse = pygame.mouse.get_pos()
        self.screen.blit(self.bg, (0, 0))

        # header
        self.text("Alchymistova dílna", (BOARD_X, 22), self.big, GOLD)
        if s.endless:
            goal = f"Nekonečná zkouška #{s.index - len(s.challenges) + 1}: vyrob {NAMES[s.target]}"
        else:
            goal = f"Úkol {s.index + 1} z {len(s.challenges)}: vyrob {NAMES[s.target]}"
        self.text(goal, (BOARD_X, 76), self.title, TEXT)
        self.text(f"Skóre  {s.score}", (WIDTH - 40, 30), self.font, GOLD, align="right")
        left = s.moves_left
        tahy_color = RED if left <= 2 else TEXT
        self.text(f"Tahy  {left} / {s.budget}", (WIDTH - 40, 66), self.font, tahy_color, align="right")

        self.draw_board(mouse, now)

        # inventory card
        inv_card = pygame.Rect(RIGHT_X, 120, RIGHT_W, 280)
        self.card(inv_card, "ZÁSOBY  (klikni surovinu, pak políčko)")
        for i, (item, n) in enumerate(self.inventory_items()):
            rect = self.inventory_rect(i)
            self.token(item, rect, selected=(item == s.selected),
                       hovered=rect.collidepoint(mouse), count=n)

        # recipes card
        rec_card = pygame.Rect(RIGHT_X, 416, RIGHT_W, 224)
        self.card(rec_card, "RECEPTY")
        for i, rec in enumerate(RECIPES):
            parts = " + ".join(NAMES[x] for x in rec.inputs)
            self.text(parts, (RIGHT_X + 16, 464 + i * 20), self.tiny, MUTED)
            self.text(f"→ {NAMES[rec.output]}", (RIGHT_X + RIGHT_W - 16, 464 + i * 20), self.tiny, TEXT, align="right")

        self.draw_buttons(mouse)
        if s.failed:
            pygame.draw.rect(self.screen, RED, (BOARD_X, 646, 6, 22), border_radius=3)
        self.text(s.message, (BOARD_X, 652), self.font, RED if s.failed else GOLD)
        if s.last_stars:
            for i in range(3):
                color = GOLD if i < s.last_stars else BUTTON
                draw_star(self.screen, (WIDTH - 100 + i * 28, 690), 11, color)
        self.draw_effects(now)
        if self.show_help:
            self.draw_help()
        pygame.display.flip()
