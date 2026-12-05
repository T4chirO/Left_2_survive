import math
import pygame
from bullet import Bullet
from settings import (
    BLINK_INTERVAL_MS,
    COLOR_GUN,
    COLOR_PLAYER,
    COLOR_PLAYER_BORDER,
    COLOR_PLAYER_HURT,
    DIAGONAL_FACTOR,
    GUN_LENGTH,
    GUN_WIDTH,
    PLAYER_BORDER_RADIUS,
    PLAYER_BORDER_WIDTH,
    PLAYER_INVULN_MS,
    PLAYER_MAX_HP,
    PLAYER_SIZE,
    PLAYER_SPEED,
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
    SHOOT_COOLDOWN_MS,
)


class Player(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.base_image = self._create_surface(COLOR_PLAYER)
        self.hurt_image = self._create_surface(COLOR_PLAYER_HURT)
        self.image = self.base_image.copy()
        self.rect = self.image.get_rect(center=(x, y))

        self.speed = PLAYER_SPEED
        self.angle = 0.0
        self.hp = PLAYER_MAX_HP
        self.last_shot_time = 0
        self.invuln_until = 0

    def _create_surface(self, fill_color):
        surface = pygame.Surface((PLAYER_SIZE, PLAYER_SIZE), pygame.SRCALPHA)
        pygame.draw.rect(
            surface,
            fill_color,
            (0, 0, PLAYER_SIZE, PLAYER_SIZE),
            border_radius=PLAYER_BORDER_RADIUS,
        )
        pygame.draw.rect(
            surface,
            COLOR_PLAYER_BORDER,
            (0, 0, PLAYER_SIZE, PLAYER_SIZE),
            width=PLAYER_BORDER_WIDTH,
            border_radius=PLAYER_BORDER_RADIUS,
        )
        return surface

    def can_shoot(self, current_time):
        return current_time - self.last_shot_time >= SHOOT_COOLDOWN_MS

    def shoot(self, current_time):
        self.last_shot_time = current_time
        muzzle_x = self.rect.centerx + math.cos(self.angle) * GUN_LENGTH
        muzzle_y = self.rect.centery + math.sin(self.angle) * GUN_LENGTH
        return Bullet(muzzle_x, muzzle_y, self.angle)

    def take_damage(self, amount, current_time):
        if current_time < self.invuln_until:
            return False
        self.hp = max(0, self.hp - amount)
        self.invuln_until = current_time + PLAYER_INVULN_MS
        return True

    def update(self):
        keys = pygame.key.get_pressed()
        dx = 0.0
        dy = 0.0

        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            dx -= self.speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            dx += self.speed
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            dy -= self.speed
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            dy += self.speed

        if dx != 0 and dy != 0:
            dx *= DIAGONAL_FACTOR
            dy *= DIAGONAL_FACTOR

        self.rect.x += round(dx)
        self.rect.y += round(dy)
        self.rect.clamp_ip(pygame.Rect(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT))

        mouse_x, mouse_y = pygame.mouse.get_pos()
        rel_x = mouse_x - self.rect.centerx
        rel_y = mouse_y - self.rect.centery
        self.angle = math.atan2(rel_y, rel_x)

        now = pygame.time.get_ticks()
        if now < self.invuln_until and (now // BLINK_INTERVAL_MS) % 2 == 0:
            self.image = self.hurt_image
        else:
            self.image = self.base_image

    def draw_aim(self, surface):
        end_x = self.rect.centerx + math.cos(self.angle) * GUN_LENGTH
        end_y = self.rect.centery + math.sin(self.angle) * GUN_LENGTH
        pygame.draw.line(
            surface,
            COLOR_GUN,
            self.rect.center,
            (int(end_x), int(end_y)),
            GUN_WIDTH,
        )