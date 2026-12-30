"""Запускать этот файл. Рядом должны лежать main.py, rpg.py и game.py."""
import math
import random

import pygame

import game

# день 5 минут, ночь 3 минуты
game.DAY, game.NIGHT = 300, 180
game.MORNING, game.EVENING, game.LIGHT_TIME = 60, 240, 270

state = None            # текущее состояние квеста
inventory_open = False
cache = {}

base_world = game.make_world
base_label = game.label
base_hero = game.draw_hero
base_cat = game.draw_cat
base_torch = game.draw_torch
base_minimap = game.draw_minimap
base_events = pygame.event.get


class TrackedGame(game.Game):
    def __init__(self):
        global state
        super().__init__()
        state = self


def pretty_world():
    """Добавляет на траву травинки, цветы и камешки."""
    world, walls, houses = base_world()
    rng = random.Random(7)

    def is_grass(x, y):
        r, g, b, _ = world.get_at((x, y))
        return g > r + 20 and g > b + 20

    for _ in range(9000):
        x = rng.randrange(8, world.get_width() - 8)
        y = rng.randrange(8, world.get_height() - 8)
        area = pygame.Rect(x - 7, y - 7, 14, 14)
        points = (area.topleft, area.topright, area.bottomleft, area.bottomright, (x, y))
        if area.collidelist(walls) != -1 or not all(is_grass(*p) for p in points):
            continue
        kind = rng.random()
        if kind < 0.82:
            color = rng.choice([(55, 125, 50), (95, 170, 70), (125, 185, 80)])
            for dx in (-4, 0, 4):
                pygame.draw.line(world, color, (x, y + 4), (x + dx, y - 4), 2)
        elif kind < 0.95:
            color = rng.choice([(250, 240, 240), (250, 210, 70), (220, 110, 180)])
            for dx, dy in ((-3, 0), (3, 0), (0, -3), (0, 3)):
                pygame.draw.circle(world, color, (x + dx, y + dy), 3)
            pygame.draw.circle(world, (230, 150, 30), (x, y), 2)
        else:
            pygame.draw.ellipse(world, (105, 110, 105), (x - 6, y - 3, 12, 8))
            pygame.draw.ellipse(world, (165, 170, 160), (x - 4, y - 3, 7, 4))
    return world, walls, houses


def label_without_clock(screen, font, text, center):
    if "Золото:" in text:
        text = text[text.index("Золото:"):]
    base_label(screen, font, text, center)


def hero_with_cat(screen, rect, step, facing):
    shadow = pygame.Surface((44, 16), pygame.SRCALPHA)
    pygame.draw.ellipse(shadow, (0, 0, 0, 70), shadow.get_rect())
    screen.blit(shadow, shadow.get_rect(center=(rect.centerx, rect.bottom)))
    if not state or state.quest != "found":
        base_hero(screen, rect, step, facing)
        return

    cat = pygame.Surface((56, 50), pygame.SRCALPHA)
    base_cat(cat, (28, 30))
    side = -1 if facing[0] < 0 else 1
    if side < 0:
        cat = pygame.transform.flip(cat, True, False)
    bob = int(math.sin(step) * 2)
    place = cat.get_rect(center=(rect.centerx + side * 14, rect.centery + bob))
    if facing[1] < 0:  # идём вверх: кот за спиной героя
        screen.blit(cat, place)
        base_hero(screen, rect, step, facing)
    else:
        base_hero(screen, rect, step, facing)
        screen.blit(cat, place)
        # рука, которая держит кота
        hand = (rect.centerx + side * 20, rect.centery + 9 + bob)
        pygame.draw.line(screen, (240, 200, 160),
                         (rect.centerx + side * 6, rect.centery + 4), hand, 6)
        pygame.draw.circle(screen, (240, 200, 160), hand, 4)


def torch_with_glow(screen, pos, burning):
    if burning:
        if "glow" not in cache:
            glow = pygame.Surface((140, 140))
            for r in range(70, 0, -5):
                k = 1 - r / 70
                pygame.draw.circle(glow, (int(80 * k), int(45 * k), int(10 * k)), (70, 70), r)
            cache["glow"] = glow
        screen.blit(cache["glow"], (pos[0] - 70, pos[1] - 105),
                    special_flags=pygame.BLEND_RGB_ADD)
    base_torch(screen, pos, burning)


def draw_inventory(screen):
    font = pygame.font.SysFont("arial", 16, bold=True)
    box = pygame.Rect(0, 0, 440, 170)
    box.center = screen.get_rect().center
    pygame.draw.rect(screen, (80, 55, 35), box, border_radius=14)
    pygame.draw.rect(screen, (210, 170, 90), box, 4, border_radius=14)
    base_label(screen, font, "Инвентарь (I — закрыть)", (box.centerx, box.y + 22))

    items = [("gold", f"Золото: {state.gold}"), ("bread", "Хлеб"), ("map", "Карта (M)")]
    if state.quest == "found":
        items.append(("cat", "Барсик"))
    for i in range(4):
        slot = pygame.Rect(box.x + 20 + i * 104, box.y + 48, 88, 88)
        pygame.draw.rect(screen, (235, 215, 170), slot, border_radius=8)
        if i >= len(items):
            continue
        kind, name = items[i]
        x, y = slot.center
        if kind == "gold":
            pygame.draw.circle(screen, (240, 190, 40), (x, y), 24)
            pygame.draw.circle(screen, (170, 120, 20), (x, y), 17, 3)
        elif kind == "bread":
            pygame.draw.ellipse(screen, (190, 125, 55), (x - 30, y - 17, 60, 34))
            for dx in (-12, 2, 16):
                pygame.draw.line(screen, (240, 200, 130), (x + dx, y - 10), (x + dx - 7, y + 4), 4)
        elif kind == "map":
            pygame.draw.rect(screen, (245, 235, 200), (x - 25, y - 20, 50, 40))
            pygame.draw.lines(screen, (180, 60, 40), False,
                              [(x - 18, y + 10), (x - 4, y - 6), (x + 6, y + 4), (x + 18, y - 12)], 3)
        else:
            base_cat(screen, (x, y + 4))
        base_label(screen, font, name, (x, slot.bottom + 16))


def minimap_and_effects(screen, world, player, npcs):
    # светлячки появляются, когда горят сумерки или ночь
    pixel = screen.get_at((screen.get_width() // 2, 2))
    if sum(pixel[:3]) < 150:
        now = pygame.time.get_ticks() / 1000
        for i in range(25):
            x = (i * 173 + math.sin(now + i) * 30) % screen.get_width()
            y = (i * 97 + math.cos(now * 0.7 + i) * 25) % screen.get_height()
            pygame.draw.circle(screen, (210, 255, 120), (x, y), 2)
    base_minimap(screen, world, player, npcs)
    if inventory_open:
        draw_inventory(screen)


def events_with_inventory():
    global inventory_open
    events = base_events()
    for event in events:
        if event.type == pygame.KEYDOWN and event.scancode == pygame.KSCAN_I:
            inventory_open = not inventory_open
    return events


game.Game = TrackedGame
game.make_world = pretty_world
game.label = label_without_clock
game.draw_hero = hero_with_cat
game.draw_torch = torch_with_glow
game.draw_minimap = minimap_and_effects
pygame.event.get = events_with_inventory

if __name__ == "__main__":
    game.main()
