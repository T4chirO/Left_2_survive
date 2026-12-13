import json
import random
import sys
import pygame
from bonus import Bonus
from enemy import Enemy, Gargantua
from player import Player
from settings import (
    BONUS_DROP_CHANCE,
    BOSS_BAR_HEIGHT,
    BOSS_BAR_WIDTH,
    BOSS_BAR_Y,
    BOSS_WAVE,
    BOSS_WARNING_MS,
    BULLET_ENEMY_HITBOX_RATIO,
    COLOR_ACCENT,
    COLOR_BG,
    COLOR_BOSS_FILL,
    COLOR_DANGER,
    COLOR_FLOOR_TINT,
    COLOR_HP_BG,
    COLOR_HP_FILL,
    COLOR_HP_LOW,
    COLOR_TEXT,
    COLOR_WARNING,
    ENEMY_SPAWN_MARGIN,
    FAST_ENEMY_UNLOCK_WAVE,
    FLOOR_TILE_SIZE,
    FONT_BUTTON_SIZE,
    FONT_HUD_SIZE,
    FONT_SMALL_SIZE,
    FONT_SUBTITLE_SIZE,
    FONT_TITLE_SIZE,
    FPS,
    HIGH_SCORE_FILE,
    HP_BAR_HEIGHT,
    HP_BAR_WIDTH,
    HP_BAR_Y,
    HUD_INFO_Y,
    HUD_PADDING,
    HUD_SHOP_Y,
    HUD_WEAPON_Y,
    IMAGES_DIR,
    INITIAL_SPAWN_DELAY_MS,
    MEDKIT_WEIGHT,
    MIN_SPAWN_DELAY_MS,
    PLAYER_ENEMY_HITBOX_RATIO,
    PLAYER_FLAME_HITBOX_RATIO,
    PLAYER_LOW_HP,
    PLAYER_MAX_HP,
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
    SPAWN_DELAY_STEP_MS,
    STATE_GAME_OVER,
    STATE_PAUSED,
    STATE_PLAYING,
    TANK_ENEMY_UNLOCK_WAVE,
    WAVE_DURATION_MS,
    WEAPONS,
    WINDOW_TITLE,
    ZOMBIE_ROAR_CHANCE,
)
from sound_manager import SoundManager
from state_manager import StateManager


class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption(WINDOW_TITLE)
        self.clock = pygame.time.Clock()
        self.running = True

        self.fonts = {
            "small": pygame.font.Font(None, FONT_SMALL_SIZE),
            "hud": pygame.font.Font(None, FONT_HUD_SIZE),
            "button": pygame.font.Font(None, FONT_BUTTON_SIZE),
            "subtitle": pygame.font.Font(None, FONT_SUBTITLE_SIZE),
            "title": pygame.font.Font(None, FONT_TITLE_SIZE),
        }

        self.sound_manager = SoundManager()
        self.sound_manager.play_menu_music()
        self.state_manager = StateManager()
        self.floor_surface = self._build_floor_surface()
        self.high_score = self._load_high_score()

        self.all_sprites = pygame.sprite.Group()
        self.bullets = pygame.sprite.Group()
        self.enemy_bullets = pygame.sprite.Group()
        self.enemies = pygame.sprite.Group()
        self.bonuses = pygame.sprite.Group()
        self.player = None
        self.boss = None
        self.score = 0
        self.coins = 0
        self.wave = 1
        self.game_time_ms = 0

    def _build_floor_surface(self):
        surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        floor_path = IMAGES_DIR / "floor.jpg"
        if floor_path.exists():
            tile = pygame.image.load(str(floor_path)).convert()
            tile = pygame.transform.smoothscale(
                tile, (FLOOR_TILE_SIZE, FLOOR_TILE_SIZE)
            )
            for x in range(0, SCREEN_WIDTH, FLOOR_TILE_SIZE):
                for y in range(0, SCREEN_HEIGHT, FLOOR_TILE_SIZE):
                    surface.blit(tile, (x, y))
            tint = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            tint.fill(COLOR_FLOOR_TINT)
            surface.blit(tint, (0, 0))
        else:
            surface.fill(COLOR_BG)
        return surface

    def _load_high_score(self):
        if not HIGH_SCORE_FILE.exists():
            return 0
        try:
            data = json.loads(HIGH_SCORE_FILE.read_text(encoding="utf-8"))
            return int(data.get("high_score", 0))
        except (OSError, ValueError, TypeError):
            return 0

    def _save_high_score(self):
        if self.score > self.high_score:
            self.high_score = self.score
            HIGH_SCORE_FILE.write_text(
                json.dumps({"high_score": self.high_score}, indent=2),
                encoding="utf-8",
            )

    def start_new_run(self):
        self.all_sprites = pygame.sprite.Group()
        self.bullets = pygame.sprite.Group()
        self.enemy_bullets = pygame.sprite.Group()
        self.enemies = pygame.sprite.Group()
        self.bonuses = pygame.sprite.Group()

        self.player = Player(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
        self.all_sprites.add(self.player)

        self.boss = None
        self.boss_spawned = False
        self.boss_warning_until_ms = 0
        self.score = 0
        self.coins = 0
        self.wave = 1
        self.game_time_ms = 0
        self.last_spawn_ms = 0
        self.wave_start_ms = 0

        diff = self.state_manager.difficulty_config
        self.spawn_delay = round(INITIAL_SPAWN_DELAY_MS * diff["spawn_mult"])
        self.sound_manager.play_game_music()

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
                return
            if self.state_manager.state == STATE_PLAYING and event.type in (
                pygame.WINDOWLEAVE,
                pygame.WINDOWFOCUSLOST,
            ):
                self.state_manager.state = STATE_PAUSED
                self.sound_manager.pause_music()
                continue
            if (
                self.state_manager.state == STATE_PLAYING
                and event.type == pygame.KEYDOWN
                and event.key == pygame.K_r
            ):
                self.player.start_reload(self.game_time_ms, self.sound_manager)
            self.state_manager.handle_event(event, self)

    def _random_spawn_pos(self):
        side = random.choice(["top", "bottom", "left", "right"])
        if side == "top":
            return random.randint(0, SCREEN_WIDTH), -ENEMY_SPAWN_MARGIN
        if side == "bottom":
            return (
                random.randint(0, SCREEN_WIDTH),
                SCREEN_HEIGHT + ENEMY_SPAWN_MARGIN,
            )
        if side == "left":
            return -ENEMY_SPAWN_MARGIN, random.randint(0, SCREEN_HEIGHT)
        return SCREEN_WIDTH + ENEMY_SPAWN_MARGIN, random.randint(0, SCREEN_HEIGHT)

    def _spawn_enemy(self):
        available = ["basic"]
        if self.wave >= FAST_ENEMY_UNLOCK_WAVE:
            available.append("fast")
        if self.wave >= TANK_ENEMY_UNLOCK_WAVE:
            available.append("tank")

        enemy_type = random.choice(available)
        x, y = self._random_spawn_pos()
        enemy = Enemy(x, y, enemy_type, self.state_manager.difficulty_config)
        self.enemies.add(enemy)
        self.all_sprites.add(enemy)

        if enemy_type == "basic" and random.random() < ZOMBIE_ROAR_CHANCE:
            self.sound_manager.play("zombie_roar")

    def _spawn_boss(self):
        x, y = self._random_spawn_pos()
        self.boss = Gargantua(
            x, y, self.state_manager.difficulty_config, self.game_time_ms
        )
        self.enemies.add(self.boss)
        self.all_sprites.add(self.boss)
        self.boss_spawned = True

    def _maybe_drop_bonus(self, pos):
        if random.random() > BONUS_DROP_CHANCE:
            return
        bonus_type = "medkit" if random.random() < MEDKIT_WEIGHT else "shotgun"
        bonus = Bonus(pos[0], pos[1], bonus_type, self.game_time_ms)
        self.bonuses.add(bonus)
        self.all_sprites.add(bonus)

    def _play_enemy_death_sound(self, enemy_type):
        mapping = {
            "basic": "zombie_death",
            "fast": "fast_death",
            "tank": "tank_death",
            "gargantua": "gargantua_death",
        }
        sound_key = mapping.get(enemy_type)
        if sound_key:
            self.sound_manager.play(sound_key)

    def _trigger_game_over(self):
        self._save_high_score()
        self.sound_manager.stop_music()
        self.sound_manager.play("player_death")
        self.state_manager.state = STATE_GAME_OVER

    def _handle_collisions(self):
        hits = pygame.sprite.groupcollide(
            self.enemies,
            self.bullets,
            False,
            True,
            pygame.sprite.collide_circle_ratio(BULLET_ENEMY_HITBOX_RATIO),
        )
        for enemy, hit_bullets in hits.items():
            for bullet in hit_bullets:
                if enemy.take_damage(bullet.damage):
                    self.score += enemy.score_value
                    self.coins += enemy.score_value
                    self._play_enemy_death_sound(enemy.enemy_type)
                    self._maybe_drop_bonus(enemy.rect.center)
                    if enemy is self.boss:
                        self.boss = None
                        self.wave += 1
                        self.wave_start_ms = self.game_time_ms
                    break

        picked_bonuses = pygame.sprite.spritecollide(
            self.player, self.bonuses, True
        )
        for bonus in picked_bonuses:
            if bonus.bonus_type == "medkit":
                self.player.heal()
                self.sound_manager.play("pickup_medkit")
            else:
                self.player.activate_shotgun(self.game_time_ms)
                self.sound_manager.play("pickup_shotgun")

        collided_enemies = pygame.sprite.spritecollide(
            self.player,
            self.enemies,
            False,
            pygame.sprite.collide_circle_ratio(PLAYER_ENEMY_HITBOX_RATIO),
        )
        if collided_enemies:
            damage = max(enemy.damage for enemy in collided_enemies)
            damaged = self.player.take_damage(
                damage, self.game_time_ms, self.sound_manager
            )
            if damaged and any(e.enemy_type == "tank" for e in collided_enemies):
                self.sound_manager.play("tank_attack")

        flame_hits = pygame.sprite.spritecollide(
            self.player,
            self.enemy_bullets,
            True,
            pygame.sprite.collide_circle_ratio(PLAYER_FLAME_HITBOX_RATIO),
        )
        if flame_hits:
            self.player.take_damage(
                flame_hits[0].damage, self.game_time_ms, self.sound_manager
            )

        if self.player.hp <= 0:
            self._trigger_game_over()

    def update(self, dt_ms):
        if self.state_manager.state != STATE_PLAYING:
            return

        if not pygame.mouse.get_focused():
            self.state_manager.state = STATE_PAUSED
            self.sound_manager.pause_music()
            return

        self.game_time_ms += dt_ms
        diff = self.state_manager.difficulty_config

        if (
            self.wave != BOSS_WAVE
            and self.game_time_ms - self.wave_start_ms >= WAVE_DURATION_MS
        ):
            self.wave += 1
            self.wave_start_ms = self.game_time_ms
            min_delay = round(MIN_SPAWN_DELAY_MS * diff["spawn_mult"])
            self.spawn_delay = max(
                min_delay, self.spawn_delay - SPAWN_DELAY_STEP_MS
            )
            if self.wave == BOSS_WAVE and not self.boss_spawned:
                self.boss_warning_until_ms = self.game_time_ms + BOSS_WARNING_MS
                self.sound_manager.play("gargantua_intro")

        if self.wave == BOSS_WAVE:
            if (
                not self.boss_spawned
                and self.game_time_ms >= self.boss_warning_until_ms
            ):
                self._spawn_boss()
        elif self.game_time_ms - self.last_spawn_ms >= self.spawn_delay:
            self._spawn_enemy()
            self.last_spawn_ms = self.game_time_ms

        if (
            pygame.mouse.get_pressed()[0]
            and self.player.can_shoot(self.game_time_ms)
        ):
            new_bullets = self.player.shoot(
                self.game_time_ms, self.sound_manager
            )
            for bullet in new_bullets:
                self.bullets.add(bullet)
                self.all_sprites.add(bullet)

        self.player.update(self.game_time_ms, self.sound_manager)
        self.bullets.update()
        self.enemy_bullets.update()
        self.bonuses.update(self.game_time_ms)

        for enemy in list(self.enemies):
            if enemy is self.boss:
                flames = enemy.update(
                    self.player.rect.center,
                    self.game_time_ms,
                    self.sound_manager,
                )
                for flame in flames:
                    self.enemy_bullets.add(flame)
                    self.all_sprites.add(flame)
            else:
                enemy.update(self.player.rect.center)

        self._handle_collisions()

    def _draw_hud(self):
        hp_text = self.fonts["hud"].render(
            f"HP: {self.player.hp}/{PLAYER_MAX_HP}", True, COLOR_TEXT
        )
        self.screen.blit(hp_text, (HUD_PADDING, HUD_PADDING))

        pygame.draw.rect(
            self.screen,
            COLOR_HP_BG,
            (HUD_PADDING, HP_BAR_Y, HP_BAR_WIDTH, HP_BAR_HEIGHT),
        )
        hp_color = COLOR_HP_LOW if self.player.hp <= PLAYER_LOW_HP else COLOR_HP_FILL
        fill_width = int(HP_BAR_WIDTH * (self.player.hp / PLAYER_MAX_HP))
        pygame.draw.rect(
            self.screen,
            hp_color,
            (HUD_PADDING, HP_BAR_Y, fill_width, HP_BAR_HEIGHT),
        )

        info_text = self.fonts["hud"].render(
            f"Очки: {self.score}   Рекорд: {self.high_score}   Волна: {self.wave}",
            True,
            COLOR_TEXT,
        )
        self.screen.blit(info_text, (HUD_PADDING, HUD_INFO_Y))

        weapon_name = "Дробовик" if self.player.weapon == "shotgun" else "Автомат"
        max_ammo = WEAPONS[self.player.weapon]["mag_size"]
        ammo = self.player.ammo[self.player.weapon]
        if self.player.is_reloading(self.game_time_ms):
            weapon_str = f"{weapon_name}: Перезарядка..."
        else:
            weapon_str = f"{weapon_name}: {ammo}/{max_ammo}"
        if self.player.weapon == "shotgun":
            left_sec = max(
                1, (self.player.shotgun_end_ms - self.game_time_ms + 999) // 1000
            )
            weapon_str += f" ({left_sec}с)"
        weapon_surf = self.fonts["small"].render(weapon_str, True, COLOR_ACCENT)
        self.screen.blit(weapon_surf, (HUD_PADDING, HUD_WEAPON_Y))

        shop_surf = self.fonts["small"].render(
            f"Баланс: {self.coins}  [B - Магазин]", True, COLOR_WARNING
        )
        self.screen.blit(shop_surf, (HUD_PADDING, HUD_SHOP_Y))

        if self.boss is not None:
            bar_x = SCREEN_WIDTH // 2 - BOSS_BAR_WIDTH // 2
            label = self.fonts["small"].render("ГАРГАНТЮА", True, COLOR_DANGER)
            self.screen.blit(
                label, label.get_rect(center=(SCREEN_WIDTH // 2, BOSS_BAR_Y - 14))
            )
            pygame.draw.rect(
                self.screen,
                COLOR_HP_BG,
                (bar_x, BOSS_BAR_Y, BOSS_BAR_WIDTH, BOSS_BAR_HEIGHT),
            )
            boss_fill = int(BOSS_BAR_WIDTH * (self.boss.hp / self.boss.max_hp))
            pygame.draw.rect(
                self.screen,
                COLOR_BOSS_FILL,
                (bar_x, BOSS_BAR_Y, boss_fill, BOSS_BAR_HEIGHT),
            )
        elif (
            self.wave == BOSS_WAVE
            and self.game_time_ms < self.boss_warning_until_ms
        ):
            warn = self.fonts["subtitle"].render(
                "ВНИМАНИЕ: ПРИБЛИЖАЕТСЯ ГАРГАНТЮА!", True, COLOR_WARNING
            )
            self.screen.blit(
                warn, warn.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 3))
            )

    def draw(self):
        self.screen.blit(self.floor_surface, (0, 0))
        if self.player is not None:
            self.all_sprites.draw(self.screen)
            self._draw_hud()

        self.state_manager.draw(self.screen, self.fonts, self)
        pygame.display.flip()

    def run(self):
        while self.running:
            dt_ms = self.clock.tick(FPS)
            self.handle_events()
            self.update(dt_ms)
            self.draw()

        pygame.quit()
        sys.exit()