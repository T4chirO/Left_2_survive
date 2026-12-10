import math
import pygame
from settings import (
    COLOR_BULLET_FIRE,
    COLOR_BULLET_PLAYER,
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
)


class Bullet(pygame.sprite.Sprite):
    def __init__(self, x, y, angle, speed, radius, damage, is_enemy=False):
        super().__init__()
        diameter = radius * 2
        color = COLOR_BULLET_FIRE if is_enemy else COLOR_BULLET_PLAYER

        self.image = pygame.Surface((diameter, diameter), pygame.SRCALPHA)
        pygame.draw.circle(self.image, color, (radius, radius), radius)
        self.rect = self.image.get_rect(center=(x, y))

        self.pos_x = float(x)
        self.pos_y = float(y)
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.damage = damage

    def update(self):
        self.pos_x += self.vx
        self.pos_y += self.vy
        self.rect.center = (round(self.pos_x), round(self.pos_y))

        out_of_bounds = (
            self.rect.right < 0
            or self.rect.left > SCREEN_WIDTH
            or self.rect.bottom < 0
            or self.rect.top > SCREEN_HEIGHT
        )
        if out_of_bounds:
            self.kill()