"""Запуск: python run.py. F: удар, R: обыскать, Q: сменить оружие."""
import math
import os
import sys
import traceback

FOLDER = os.path.dirname(os.path.abspath(__file__))
os.chdir(FOLDER)
sys.path.insert(0, FOLDER)


def start():
    import pygame

    import village
    import fight
    import game
    import rpg
    

    old_events = pygame.event.get
    old_label = rpg.label

    def events(*args, **kwargs):
        result = old_events(*args, **kwargs)
        hit = pygame.KSCAN_F in fight.pressed
        search = pygame.KSCAN_R in fight.pressed
        fight.pressed.difference_update({pygame.KSCAN_SPACE, pygame.KSCAN_F})
        if hit:  # внутри fight.py удар висит на SPACE
            fight.pressed.add(pygame.KSCAN_SPACE)
        if search:  # а обыск на F
            fight.pressed.add(pygame.KSCAN_F)
        return result

    def label(screen, font, text, pos):
        text = text.replace("F: обыскать", "R: обыскать").replace("Пробел: удар", "F: удар")
        old_label(screen, font, text, pos)

    def draw_torch(screen, pos, burning, glow=None):
        x, y = pos
        if burning and glow is not None:
            screen.blit(glow, (x - 70, y - 105), special_flags=pygame.BLEND_RGB_ADD)
        pygame.draw.line(screen, (100, 65, 35), (x, y + 16), (x, y - 20), 6)
        pygame.draw.rect(screen, (60, 55, 55), (x - 7, y - 27, 14, 9))
        if burning:
            flick = math.sin(pygame.time.get_ticks() / 80 + x) * 3
            for color, w, h in (((230, 90, 30), 9, 22), ((255, 190, 50), 6, 15),
                                ((255, 245, 180), 3, 8)):
                pygame.draw.polygon(screen, color, [(x - w, y - 29), (x + flick, y - 29 - h),
                                                    (x + w, y - 29), (x, y - 24)])

    pygame.event.get = events
    rpg.label = label
    game.draw_torch = draw_torch
    game.main()


if __name__ == "__main__":
    try:
        start()
    except Exception:
        error = traceback.format_exc()
        print(error)
        with open("error.txt", "w", encoding="utf-8") as file:
            file.write(error)
        input("Игра упала. Текст ошибки сохранён в error.txt. Нажми Enter...")
