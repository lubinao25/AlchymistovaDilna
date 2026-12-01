import pygame

from .ui import HEIGHT, WIDTH, UI


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Alchymistova dílna")
    ui = UI(screen)
    clock = pygame.time.Clock()
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            else:
                ui.handle_event(event)
        ui.draw()
        clock.tick(30)
    pygame.quit()


if __name__ == "__main__":
    main()
