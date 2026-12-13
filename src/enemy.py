import math
import pygame
from bullet import Bullet
from settings import (
    ENEMY_TYPES,
    GARGANTUA_CHARGE_MS,
    GARGANTUA_CHARGE_SPEED,
    GARGANTUA_CHASE_MS,
    GARGANTUA_DAMAGE,
    GARGANTUA_FIRE_DAMAGE,
    GARGANTUA_FIRE_MS,
    GARGANTUA_FIRE_RADIUS,
    GARGANTUA_FIRE_RATE_MS,
    GARGANTUA_FIRE_SPEED,
    GARGANTUA_FIRE_SPREAD_DEG,
    GARGANTUA_HP,
    GARGANTUA_SCORE,
    GARGANTUA_SIZE,
    GARGANTUA_SPEED,
    GARGANTUA_STEP_INTERVAL_MS,
    IMAGES_DIR,
)


def _scale_proportional(raw_image, target_size):
    width, height = raw_image.get_size()
    scale = target_size / max(width, height)
    new_size = (max(1, round(width * scale)), max(1, round(height * scale)))
    return pygame.transform.smoothscale(raw_image, new_size)


class Enemy(pygame.sprite.Sprite):
    def __init__(self, x, y, enemy_type, difficulty_cfg):
        super().__init__()
        self.enemy_type = enemy_type
        cfg = ENEMY_TYPES[enemy_type]

        raw_image = pygame.image.load(
            str(IMAGES_DIR / cfg["image"])
        ).convert_alpha()
        self.base_image = _scale_proportional(raw_image, cfg["size"])
        self.image = self.base_image
        self.rect = self.image.get_rect(center=(x, y))

        self.pos_x = float(x)
        self.pos_y = float(y)
        self.speed = cfg["speed"] * difficulty_cfg["speed_mult"]
        self.hp = max(1, round(cfg["hp"] * difficulty_cfg["hp_mult"]))
        self.damage = max(1, round(cfg["damage"] * difficulty_cfg["damage_mult"]))
        self.score_value = cfg["score"]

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
            angle_deg = -math.degrees(math.atan2(dy, dx))
            self.image = pygame.transform.rotate(self.base_image, angle_deg)
            self.rect = self.image.get_rect(
                center=(round(self.pos_x), round(self.pos_y))
            )


class Gargantua(pygame.sprite.Sprite):
    def __init__(self, x, y, difficulty_cfg, game_time_ms):
        super().__init__()
        self.enemy_type = "gargantua"
        self.idle_image = self._load_sprite("gargantua_idle.png")
        self.fire_image = self._load_sprite("gargantua_fire.png")
        self.image = self.idle_image
        self.rect = self.image.get_rect(center=(x, y))

        self.pos_x = float(x)
        self.pos_y = float(y)
        self.max_hp = max(1, round(GARGANTUA_HP * difficulty_cfg["hp_mult"]))
        self.hp = self.max_hp
        self.speed = GARGANTUA_SPEED * difficulty_cfg["speed_mult"]
        self.charge_speed = GARGANTUA_CHARGE_SPEED * difficulty_cfg["speed_mult"]
        self.damage = max(
            1, round(GARGANTUA_DAMAGE * difficulty_cfg["damage_mult"])
        )
        self.fire_damage = max(
            1, round(GARGANTUA_FIRE_DAMAGE * difficulty_cfg["damage_mult"])
        )
        self.score_value = GARGANTUA_SCORE

        self.mode = "chase"
        self.mode_end_ms = game_time_ms + GARGANTUA_CHASE_MS
        self.last_step_ms = game_time_ms
        self.last_fire_ms = game_time_ms
        self.charge_dir = (0.0, 0.0)
        self.angle_rad = 0.0

    def _load_sprite(self, filename):
        raw_image = pygame.image.load(str(IMAGES_DIR / filename)).convert_alpha()
        return _scale_proportional(raw_image, GARGANTUA_SIZE)

    def take_damage(self, amount):
        self.hp -= amount
        if self.hp <= 0:
            self.kill()
            return True
        return False

    def update(self, target_pos, game_time_ms, sound_manager):
        spawned_flames = []
        dx = target_pos[0] - self.pos_x
        dy = target_pos[1] - self.pos_y
        distance = math.hypot(dx, dy)
        if distance > 0:
            self.angle_rad = math.atan2(dy, dx)

        if game_time_ms >= self.mode_end_ms:
            if self.mode == "chase":
                self.mode = "charge"
                self.mode_end_ms = game_time_ms + GARGANTUA_CHARGE_MS
                if distance > 0:
                    self.charge_dir = (dx / distance, dy / distance)
                sound_manager.play("gargantua_roar")
            elif self.mode == "charge":
                self.mode = "fire"
                self.mode_end_ms = game_time_ms + GARGANTUA_FIRE_MS
                self.last_fire_ms = game_time_ms
                sound_manager.play("gargantua_fire")
            else:
                self.mode = "chase"
                self.mode_end_ms = game_time_ms + GARGANTUA_CHASE_MS

        if self.mode == "chase":
            if distance > 0:
                self.pos_x += (dx / distance) * self.speed
                self.pos_y += (dy / distance) * self.speed
            if game_time_ms - self.last_step_ms >= GARGANTUA_STEP_INTERVAL_MS:
                self.last_step_ms = game_time_ms
                sound_manager.play_random_step()
            base_sprite = self.idle_image
        elif self.mode == "charge":
            self.pos_x += self.charge_dir[0] * self.charge_speed
            self.pos_y += self.charge_dir[1] * self.charge_speed
            base_sprite = self.idle_image
        else:
            if game_time_ms - self.last_fire_ms >= GARGANTUA_FIRE_RATE_MS:
                self.last_fire_ms = game_time_ms
                spread = math.radians(GARGANTUA_FIRE_SPREAD_DEG)
                for offset in (-spread, 0.0, spread):
                    spawned_flames.append(
                        Bullet(
                            self.pos_x,
                            self.pos_y,
                            self.angle_rad + offset,
                            GARGANTUA_FIRE_SPEED,
                            GARGANTUA_FIRE_RADIUS,
                            self.fire_damage,
                            is_enemy=True,
                        )
                    )
            base_sprite = self.fire_image

        self.image = pygame.transform.rotate(
            base_sprite, -math.degrees(self.angle_rad)
        )
        self.rect = self.image.get_rect(
            center=(round(self.pos_x), round(self.pos_y))
        )
        return spawned_flames