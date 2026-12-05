import math
import pygame
from settings import ENEMY_BORDER_RADIUS, ENEMY_TYPES


class Enemy(pygame.sprite.Sprite):
    def __init__(self, x, y, enemy_type="basic"):
        super().__init__()
        config = ENEMY_TYPES[enemy_type]
        size = config["size"]

        self.image = pygame.Surface((size, size), pygame.SRCALPHA)
        pygame.draw.rect(
            self.image,
            config["color"],
            (0, 0, size, size),
            border_radius=ENEMY_BORDER_RADIUS,
        )
        self.rect = self.image.get_rect(center=(x, y))

        self.pos_x = float(x)
        self.pos_y = float(y)
        self.speed = config["speed"]
        self.hp = config["hp"]
        self.damage = config["damage"]
        self.score_value = config["score"]

    def take_damage(self, amount):
        self.hp -= amount
        if self.hp <= 0:
            self.kill()
            return True
        return False

    def update(self, target_pos):
        dx = target_pos[0] - self.pos_x
        dy = target_pos[1] - self.pos_y
        distance = math.hypot(dx, dy)

        if distance > 0:
            self.pos_x += (dx / distance) * self.speed
            self.pos_y += (dy / distance) * self.speed
            self.rect.center = (round(self.pos_x), round(self.pos_y))