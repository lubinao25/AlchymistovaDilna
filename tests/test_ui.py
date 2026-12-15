import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame

from alchemist_workshop.ui import BOARD_X, BOARD_Y, CELL, HEIGHT, UI, WIDTH


def test_ui_headless_play_through():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    ui = UI(screen, show_help=False)
    ui.draw()
    click = lambda pos: ui.handle_event(
        pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=pos)
    )
    names = [i for i, _ in ui.inventory_items()]
    click(ui.inventory_rect(names.index("herb")).center)
    click((BOARD_X + 42, BOARD_Y + 42))  # cell (0, 0)
    assert ui.state.board == {(0, 0): "herb"}
    names = [i for i, _ in ui.inventory_items()]
    click(ui.inventory_rect(names.index("water")).center)
    click((BOARD_X + CELL + 42, BOARD_Y + 42))  # cell (0, 1)
    ui.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))
    assert ui.state.index == 1
    ui.draw()
    pygame.quit()


def test_help_overlay_swallows_first_click():
    os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    ui = UI(screen)  # help shown at start
    assert ui.show_help
    ui.handle_event(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(0, 0)))
    assert not ui.show_help
    ui.draw()
    pygame.quit()
