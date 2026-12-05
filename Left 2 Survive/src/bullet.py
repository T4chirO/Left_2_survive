import math
import pygame
from settings import (
    BULLET_DAMAGE,
    BULLET_RADIUS,
    BULLET_SPEED,
    COLOR_BULLET,
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
)


class Bullet(pygame.sprite.Sprite):
    def __init__(self, x, y, angle):
        super().__init__()
        diameter = BULLET_RADIUS * 2
        self.image = pygame.Surface((diameter, diameter), pygame.SRCALPHA)
        pygame.draw.circle(
            self.image,
            COLOR_BULLET,
            (BULLET_RADIUS, BULLET_RADIUS),
            BULLET_RADIUS,
        )
        self.rect = self.image.get_rect(center=(x, y))
        self.pos_x = float(x)
        self.pos_y = float(y)
        self.vx = math.cos(angle) * BULLET_SPEED
        self.vy = math.sin(angle) * BULLET_SPEED
        self.damage = BULLET_DAMAGE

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