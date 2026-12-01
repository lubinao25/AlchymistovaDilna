import os

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

import pygame

from alchemist_workshop.ui import HEIGHT, UI, WIDTH


def test_ui_headless_play_through():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    ui = UI(screen)
    ui.draw()
    click = lambda pos: ui.handle_event(
        pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=pos)
    )
    names = [i for i, _ in ui.inventory_items()]
    click(ui.inventory_rect(names.index("herb")).center)
    click((30 + 44, 110 + 44))  # cell (0, 0)
    assert ui.state.board == {(0, 0): "herb"}
    names = [i for i, _ in ui.inventory_items()]
    click(ui.inventory_rect(names.index("water")).center)
    click((30 + 88 + 44, 110 + 44))  # cell (0, 1)
    ui.handle_event(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))
    assert ui.state.index == 1
    ui.draw()
    pygame.quit()
