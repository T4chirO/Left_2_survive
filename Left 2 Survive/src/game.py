import random
import sys
import pygame
from enemy import Enemy
from player import Player
from settings import (
    ARMORED_ENEMY_UNLOCK_WAVE,
    COLOR_BG,
    COLOR_GAME_OVER,
    COLOR_GRID,
    COLOR_HP_BG,
    COLOR_HP_FILL,
    COLOR_OVERLAY,
    COLOR_TEXT,
    ENEMY_SPAWN_MARGIN,
    FAST_ENEMY_UNLOCK_WAVE,
    FPS,
    GAME_OVER_HINT_OFFSET_Y,
    GAME_OVER_SCORE_OFFSET_Y,
    GAME_OVER_TITLE_OFFSET_Y,
    GRID_SIZE,
    HP_BAR_HEIGHT,
    HP_BAR_OFFSET_Y,
    HP_BAR_WIDTH,
    HUD_FONT_SIZE,
    HUD_PADDING,
    INITIAL_SPAWN_DELAY_MS,
    MIN_SPAWN_DELAY_MS,
    PLAYER_MAX_HP,
    SCORE_OFFSET_Y,
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
    SPAWN_DELAY_STEP_MS,
    TITLE_FONT_SIZE,
    WAVE_DURATION_MS,
    WINDOW_TITLE,
)


class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption(WINDOW_TITLE)
        self.clock = pygame.time.Clock()
        self.hud_font = pygame.font.Font(None, HUD_FONT_SIZE)
        self.title_font = pygame.font.Font(None, TITLE_FONT_SIZE)
        self.running = True
        self.reset_game()

    def reset_game(self):
        self.all_sprites = pygame.sprite.Group()
        self.bullets = pygame.sprite.Group()
        self.enemies = pygame.sprite.Group()

        self.player = Player(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
        self.all_sprites.add(self.player)

        self.score = 0
        self.wave = 1
        self.game_over = False

        now = pygame.time.get_ticks()
        self.last_spawn_time = now
        self.wave_start_time = now
        self.spawn_delay = INITIAL_SPAWN_DELAY_MS

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN and self.game_over:
                if event.key == pygame.K_r:
                    self.reset_game()

    def choose_enemy_type(self):
        available = ["basic"]
        if self.wave >= FAST_ENEMY_UNLOCK_WAVE:
            available.append("fast")
        if self.wave >= ARMORED_ENEMY_UNLOCK_WAVE:
            available.append("armored")
        return random.choice(available)

    def spawn_enemy(self):
        side = random.choice(["top", "bottom", "left", "right"])
        if side == "top":
            x = random.randint(0, SCREEN_WIDTH)
            y = -ENEMY_SPAWN_MARGIN
        elif side == "bottom":
            x = random.randint(0, SCREEN_WIDTH)
            y = SCREEN_HEIGHT + ENEMY_SPAWN_MARGIN
        elif side == "left":
            x = -ENEMY_SPAWN_MARGIN
            y = random.randint(0, SCREEN_HEIGHT)
        else:
            x = SCREEN_WIDTH + ENEMY_SPAWN_MARGIN
            y = random.randint(0, SCREEN_HEIGHT)

        enemy = Enemy(x, y, self.choose_enemy_type())
        self.enemies.add(enemy)
        self.all_sprites.add(enemy)

    def handle_collisions(self, current_time):
        hits = pygame.sprite.groupcollide(self.enemies, self.bullets, False, True)
        for enemy, hit_bullets in hits.items():
            for bullet in hit_bullets:
                if enemy.take_damage(bullet.damage):
                    self.score += enemy.score_value
                    break

        collided_enemies = pygame.sprite.spritecollide(
            self.player, self.enemies, False
        )
        if collided_enemies:
            damage = max(enemy.damage for enemy in collided_enemies)
            self.player.take_damage(damage, current_time)
            if self.player.hp <= 0:
                self.game_over = True

    def update(self):
        if self.game_over:
            return

        now = pygame.time.get_ticks()

        if now - self.wave_start_time >= WAVE_DURATION_MS:
            self.wave += 1
            self.wave_start_time = now
            self.spawn_delay = max(
                MIN_SPAWN_DELAY_MS, self.spawn_delay - SPAWN_DELAY_STEP_MS
            )

        if pygame.mouse.get_pressed()[0] and self.player.can_shoot(now):
            bullet = self.player.shoot(now)
            self.bullets.add(bullet)
            self.all_sprites.add(bullet)

        if now - self.last_spawn_time >= self.spawn_delay:
            self.spawn_enemy()
            self.last_spawn_time = now

        self.player.update()
        self.bullets.update()
        self.enemies.update(self.player.rect.center)
        self.handle_collisions(now)

    def draw_grid(self):
        for x in range(0, SCREEN_WIDTH, GRID_SIZE):
            pygame.draw.line(self.screen, COLOR_GRID, (x, 0), (x, SCREEN_HEIGHT))
        for y in range(0, SCREEN_HEIGHT, GRID_SIZE):
            pygame.draw.line(self.screen, COLOR_GRID, (0, y), (SCREEN_WIDTH, y))

    def draw_hud(self):
        hp_text = self.hud_font.render(
            f"HP: {self.player.hp}/{PLAYER_MAX_HP}", True, COLOR_TEXT
        )
        self.screen.blit(hp_text, (HUD_PADDING, HUD_PADDING))

        pygame.draw.rect(
            self.screen,
            COLOR_HP_BG,
            (HUD_PADDING, HP_BAR_OFFSET_Y, HP_BAR_WIDTH, HP_BAR_HEIGHT),
        )
        fill_width = int(HP_BAR_WIDTH * (self.player.hp / PLAYER_MAX_HP))
        pygame.draw.rect(
            self.screen,
            COLOR_HP_FILL,
            (HUD_PADDING, HP_BAR_OFFSET_Y, fill_width, HP_BAR_HEIGHT),
        )

        score_text = self.hud_font.render(
            f"Очки: {self.score}   Волна: {self.wave}", True, COLOR_TEXT
        )
        self.screen.blit(score_text, (HUD_PADDING, SCORE_OFFSET_Y))

    def draw_game_over(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill(COLOR_OVERLAY)
        self.screen.blit(overlay, (0, 0))

        center_x = SCREEN_WIDTH // 2
        center_y = SCREEN_HEIGHT // 2

        title_surf = self.title_font.render("GAME OVER", True, COLOR_GAME_OVER)
        title_rect = title_surf.get_rect(
            center=(center_x, center_y + GAME_OVER_TITLE_OFFSET_Y)
        )
        self.screen.blit(title_surf, title_rect)

        score_surf = self.hud_font.render(
            f"Итоговый счёт: {self.score} (Волна {self.wave})", True, COLOR_TEXT
        )
        score_rect = score_surf.get_rect(
            center=(center_x, center_y + GAME_OVER_SCORE_OFFSET_Y)
        )
        self.screen.blit(score_surf, score_rect)

        hint_surf = self.hud_font.render(
            "Нажми R, чтобы начать заново", True, COLOR_TEXT
        )
        hint_rect = hint_surf.get_rect(
            center=(center_x, center_y + GAME_OVER_HINT_OFFSET_Y)
        )
        self.screen.blit(hint_surf, hint_rect)

    def draw(self):
        self.screen.fill(COLOR_BG)
        self.draw_grid()
        self.all_sprites.draw(self.screen)
        self.player.draw_aim(self.screen)
        self.draw_hud()

        if self.game_over:
            self.draw_game_over()

        pygame.display.flip()

    def run(self):
        while self.running:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)

        pygame.quit()
        sys.exit()