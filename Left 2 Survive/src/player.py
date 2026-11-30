import math
import pygame
from settings import (
    COLOR_GUN,
    COLOR_PLAYER,
    COLOR_PLAYER_BORDER,
    PLAYER_SIZE,
    PLAYER_SPEED,
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
)


class Player(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.base_image = pygame.Surface((PLAYER_SIZE, PLAYER_SIZE), pygame.SRCALPHA)
        pygame.draw.rect(
            self.base_image,
            COLOR_PLAYER,
            (0, 0, PLAYER_SIZE, PLAYER_SIZE),
            border_radius=8,
        )
        pygame.draw.rect(
            self.base_image,
            COLOR_PLAYER_BORDER,
            (0, 0, PLAYER_SIZE, PLAYER_SIZE),
            width=2,
            border_radius=8,
        )
        self.image = self.base_image.copy()
        self.rect = self.image.get_rect(center=(x, y))
        self.speed = PLAYER_SPEED
        self.angle = 0

    def update(self):
        keys = pygame.key.get_pressed()
        dx = 0
        dy = 0

        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            dx -= self.speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            dx += self.speed
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            dy -= self.speed
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            dy += self.speed

        if dx != 0 and dy != 0:
            dx *= 0.7071
            dy *= 0.7071

        self.rect.x += round(dx)
        self.rect.y += round(dy)
        self.rect.clamp_ip(pygame.Rect(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT))

        mouse_x, mouse_y = pygame.mouse.get_pos()
        rel_x = mouse_x - self.rect.centerx
        rel_y = mouse_y - self.rect.centery
        self.angle = math.atan2(rel_y, rel_x)

    def draw_aim(self, surface):
        end_x = self.rect.centerx + math.cos(self.angle) * 26
        end_y = self.rect.centery + math.sin(self.angle) * 26
        pygame.draw.line(
            surface,
            COLOR_GUN,
            self.rect.center,
            (int(end_x), int(end_y)),
            4,
        )