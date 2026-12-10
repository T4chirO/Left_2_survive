import math
import pygame
from bullet import Bullet
from settings import (
    BLINK_INTERVAL_MS,
    DIAGONAL_FACTOR,
    IMAGES_DIR,
    LOW_HP_BREATH_INTERVAL_MS,
    MEDKIT_HEAL_AMOUNT,
    MUZZLE_OFFSET,
    PLAYER_INVULN_MS,
    PLAYER_LOW_HP,
    PLAYER_MAX_HP,
    PLAYER_SIZE,
    PLAYER_SPEED,
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
    SHOP_DAMAGE_STEP,
    SHOTGUN_DURATION_MS,
    SPRITE_UP_OFFSET_DEG,
    WEAPONS,
)


class Player(pygame.sprite.Sprite):
    def __init__(self, x, y):
        super().__init__()
        self.sprites = {
            "rifle": self._load_sprite("player_rifle.png"),
            "shotgun": self._load_sprite("player_shotgun.png"),
        }
        self.weapon = "rifle"
        self.image = self.sprites[self.weapon]
        self.rect = self.image.get_rect(center=(x, y))

        self.speed = PLAYER_SPEED
        self.angle = 0.0
        self.hp = PLAYER_MAX_HP
        self.damage_bonus = 0

        self.ammo = {
            "rifle": WEAPONS["rifle"]["mag_size"],
            "shotgun": WEAPONS["shotgun"]["mag_size"],
        }
        self.last_shot_ms = 0
        self.reload_end_ms = 0
        self.shotgun_end_ms = 0
        self.invuln_until_ms = 0
        self.last_breath_ms = 0
        self.low_hp_warned = False

    def _load_sprite(self, filename):
        raw_image = pygame.image.load(str(IMAGES_DIR / filename)).convert_alpha()
        return pygame.transform.smoothscale(
            raw_image, (PLAYER_SIZE, PLAYER_SIZE)
        )

    def is_reloading(self, game_time_ms):
        return game_time_ms < self.reload_end_ms

    def start_reload(self, game_time_ms, sound_manager):
        max_ammo = WEAPONS[self.weapon]["mag_size"]
        if self.is_reloading(game_time_ms) or self.ammo[self.weapon] >= max_ammo:
            return
        self.reload_end_ms = game_time_ms + WEAPONS[self.weapon]["reload_ms"]
        self.ammo[self.weapon] = max_ammo
        sound_key = (
            "shotgun_reload" if self.weapon == "shotgun" else "rifle_reload"
        )
        sound_manager.play(sound_key)

    def can_shoot(self, game_time_ms):
        cooldown = WEAPONS[self.weapon]["cooldown_ms"]
        return (
            not self.is_reloading(game_time_ms)
            and game_time_ms - self.last_shot_ms >= cooldown
            and self.ammo[self.weapon] > 0
        )

    def shoot(self, game_time_ms, sound_manager):
        cfg = WEAPONS[self.weapon]
        self.last_shot_ms = game_time_ms
        self.ammo[self.weapon] -= 1

        muzzle_x = self.rect.centerx + math.cos(self.angle) * MUZZLE_OFFSET
        muzzle_y = self.rect.centery + math.sin(self.angle) * MUZZLE_OFFSET

        bullets = []
        pellets = cfg["pellets"]
        spread_rad = math.radians(cfg["spread_deg"])
        total_damage = cfg["damage"] + self.damage_bonus

        if pellets == 1:
            bullets.append(
                Bullet(
                    muzzle_x,
                    muzzle_y,
                    self.angle,
                    cfg["bullet_speed"],
                    cfg["bullet_radius"],
                    total_damage,
                )
            )
        else:
            start_angle = self.angle - spread_rad / 2
            step = spread_rad / (pellets - 1)
            for idx in range(pellets):
                pellet_angle = start_angle + step * idx
                bullets.append(
                    Bullet(
                        muzzle_x,
                        muzzle_y,
                        pellet_angle,
                        cfg["bullet_speed"],
                        cfg["bullet_radius"],
                        total_damage,
                    )
                )

        sound_key = (
            "shotgun_shot" if self.weapon == "shotgun" else "rifle_shot"
        )
        sound_manager.play(sound_key)

        if self.ammo[self.weapon] <= 0:
            self.start_reload(game_time_ms, sound_manager)

        return bullets

    def activate_shotgun(self, game_time_ms, duration_ms=SHOTGUN_DURATION_MS):
        self.weapon = "shotgun"
        self.ammo["shotgun"] = WEAPONS["shotgun"]["mag_size"]
        self.reload_end_ms = 0
        self.shotgun_end_ms = game_time_ms + duration_ms

    def upgrade_damage(self):
        self.damage_bonus += SHOP_DAMAGE_STEP

    def heal(self):
        self.hp = min(PLAYER_MAX_HP, self.hp + MEDKIT_HEAL_AMOUNT)
        if self.hp > PLAYER_LOW_HP:
            self.low_hp_warned = False

    def take_damage(self, amount, game_time_ms, sound_manager):
        if game_time_ms < self.invuln_until_ms:
            return False
        self.hp = max(0, self.hp - amount)
        self.invuln_until_ms = game_time_ms + PLAYER_INVULN_MS
        sound_manager.play("player_hurt")

        if 0 < self.hp <= PLAYER_LOW_HP and not self.low_hp_warned:
            self.low_hp_warned = True
            self.last_breath_ms = game_time_ms
            sound_manager.play("low_hp_warn")
        return True

    def update(self, game_time_ms, sound_manager):
        if self.weapon == "shotgun" and game_time_ms >= self.shotgun_end_ms:
            self.weapon = "rifle"
            self.reload_end_ms = 0

        if (
            0 < self.hp <= PLAYER_LOW_HP
            and game_time_ms - self.last_breath_ms >= LOW_HP_BREATH_INTERVAL_MS
        ):
            self.last_breath_ms = game_time_ms
            sound_manager.play("low_hp_breath")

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

        deg_angle = -math.degrees(self.angle) - SPRITE_UP_OFFSET_DEG
        rotated = pygame.transform.rotate(self.sprites[self.weapon], deg_angle)

        if (
            game_time_ms < self.invuln_until_ms
            and (game_time_ms // BLINK_INTERVAL_MS) % 2 == 0
        ):
            rotated = rotated.copy()
            rotated.set_alpha(110)

        self.image = rotated
        self.rect = self.image.get_rect(center=self.rect.center)