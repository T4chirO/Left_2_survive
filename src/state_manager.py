import pygame
from settings import (
    BUTTON_BORDER_WIDTH,
    BUTTON_GAP,
    BUTTON_HEIGHT,
    BUTTON_RADIUS,
    BUTTON_WIDTH,
    COLOR_ACCENT,
    COLOR_BUTTON,
    COLOR_BUTTON_BORDER,
    COLOR_BUTTON_HOVER,
    COLOR_DANGER,
    COLOR_MENU_OVERLAY,
    COLOR_PAUSE_OVERLAY,
    COLOR_TEXT,
    COLOR_WARNING,
    DIFFICULTIES,
    DIFFICULTY_ORDER,
    MEDKIT_HEAL_AMOUNT,
    MENU_RECORD_Y,
    MENU_START_Y,
    MENU_TITLE_Y,
    PLAYER_MAX_HP,
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
    SHOP_PRICE_DAMAGE,
    SHOP_PRICE_MEDKIT,
    SHOP_PRICE_SHOTGUN,
    SHOP_SHOTGUN_DURATION_MS,
    STATE_CONTROLS,
    STATE_GAME_OVER,
    STATE_MENU,
    STATE_PAUSED,
    STATE_PLAYING,
    STATE_SHOP,
)


class Button:
    def __init__(self, center_x, top_y, text, action):
        self.rect = pygame.Rect(0, top_y, BUTTON_WIDTH, BUTTON_HEIGHT)
        self.rect.centerx = center_x
        self.text = text
        self.action = action

    def draw(self, screen, font, mouse_pos):
        hovered = self.rect.collidepoint(mouse_pos)
        bg_color = COLOR_BUTTON_HOVER if hovered else COLOR_BUTTON
        pygame.draw.rect(
            screen, bg_color, self.rect, border_radius=BUTTON_RADIUS
        )
        pygame.draw.rect(
            screen,
            COLOR_BUTTON_BORDER,
            self.rect,
            width=BUTTON_BORDER_WIDTH,
            border_radius=BUTTON_RADIUS,
        )
        label = font.render(self.text, True, COLOR_TEXT)
        screen.blit(label, label.get_rect(center=self.rect.center))

    def is_clicked(self, event):
        return (
            event.type == pygame.MOUSEBUTTONDOWN
            and event.button == 1
            and self.rect.collidepoint(event.pos)
        )


class StateManager:
    def __init__(self):
        self.state = STATE_MENU
        self.difficulty_idx = 1
        center_x = SCREEN_WIDTH // 2
        step = BUTTON_HEIGHT + BUTTON_GAP

        self.menu_buttons = [
            Button(center_x, MENU_START_Y, "Играть", "play"),
            Button(center_x, MENU_START_Y + step, "", "difficulty"),
            Button(center_x, MENU_START_Y + step * 2, "Управление", "controls"),
            Button(center_x, MENU_START_Y + step * 3, "Выход", "quit"),
        ]
        self.controls_buttons = [
            Button(center_x, SCREEN_HEIGHT - 90, "Назад в меню", "menu"),
        ]
        self.pause_buttons = [
            Button(center_x, 260, "Продолжить", "resume"),
            Button(center_x, 260 + step, "Начать заново", "restart"),
            Button(center_x, 260 + step * 2, "В главное меню", "menu"),
        ]
        self.shop_buttons = [
            Button(
                center_x,
                220,
                f"Аптечка (+{MEDKIT_HEAL_AMOUNT} HP) - {SHOP_PRICE_MEDKIT}",
                "buy_medkit",
            ),
            Button(
                center_x,
                220 + step,
                f"Дробовик (15 сек) - {SHOP_PRICE_SHOTGUN}",
                "buy_shotgun",
            ),
            Button(
                center_x,
                220 + step * 2,
                f"+1 к урону пуль - {SHOP_PRICE_DAMAGE}",
                "buy_damage",
            ),
            Button(center_x, 220 + step * 3, "Вернуться в бой (B)", "resume"),
        ]
        self.game_over_buttons = [
            Button(center_x, 360, "Играть снова", "restart"),
            Button(center_x, 360 + step, "В главное меню", "menu"),
        ]
        self._refresh_difficulty_label()

    @property
    def difficulty_key(self):
        return DIFFICULTY_ORDER[self.difficulty_idx]

    @property
    def difficulty_config(self):
        return DIFFICULTIES[self.difficulty_key]

    def _refresh_difficulty_label(self):
        label = self.difficulty_config["label"]
        self.menu_buttons[1].text = f"Сложность: {label}"

    def _cycle_difficulty(self):
        self.difficulty_idx = (self.difficulty_idx + 1) % len(DIFFICULTY_ORDER)
        self._refresh_difficulty_label()

    def handle_event(self, event, game):
        if event.type == pygame.KEYDOWN:
            if self.state == STATE_PLAYING and event.key in (
                pygame.K_ESCAPE,
                pygame.K_p,
            ):
                self.state = STATE_PAUSED
                game.sound_manager.pause_music()
                return
            if self.state == STATE_PLAYING and event.key == pygame.K_b:
                self.state = STATE_SHOP
                game.sound_manager.pause_music()
                return
            if self.state == STATE_PAUSED and event.key in (
                pygame.K_ESCAPE,
                pygame.K_p,
            ):
                self.state = STATE_PLAYING
                game.sound_manager.resume_music()
                return
            if self.state == STATE_SHOP and event.key in (
                pygame.K_ESCAPE,
                pygame.K_b,
            ):
                self.state = STATE_PLAYING
                game.sound_manager.resume_music()
                return
            if self.state == STATE_GAME_OVER and event.key == pygame.K_r:
                game.start_new_run()
                self.state = STATE_PLAYING
                return

        if self.state == STATE_MENU:
            self._handle_buttons(event, self.menu_buttons, game)
        elif self.state == STATE_CONTROLS:
            self._handle_buttons(event, self.controls_buttons, game)
        elif self.state == STATE_PAUSED:
            self._handle_buttons(event, self.pause_buttons, game)
        elif self.state == STATE_SHOP:
            self._handle_buttons(event, self.shop_buttons, game)
        elif self.state == STATE_GAME_OVER:
            self._handle_buttons(event, self.game_over_buttons, game)

    def _handle_buttons(self, event, buttons, game):
        for button in buttons:
            if not button.is_clicked(event):
                continue
            action = button.action
            if action == "buy_medkit":
                if (
                    game.coins >= SHOP_PRICE_MEDKIT
                    and game.player.hp < PLAYER_MAX_HP
                ):
                    game.coins -= SHOP_PRICE_MEDKIT
                    game.player.heal()
                    game.sound_manager.play("pickup_medkit")
            elif action == "buy_shotgun":
                if game.coins >= SHOP_PRICE_SHOTGUN:
                    game.coins -= SHOP_PRICE_SHOTGUN
                    game.player.activate_shotgun(
                        game.game_time_ms, SHOP_SHOTGUN_DURATION_MS
                    )
                    game.sound_manager.play("pickup_shotgun")
            elif action == "buy_damage":
                if game.coins >= SHOP_PRICE_DAMAGE:
                    game.coins -= SHOP_PRICE_DAMAGE
                    game.player.upgrade_damage()
                    game.sound_manager.play("menu_click")
            elif action == "play" or action == "restart":
                game.sound_manager.play("menu_click")
                game.start_new_run()
                self.state = STATE_PLAYING
            elif action == "difficulty":
                game.sound_manager.play("menu_click")
                self._cycle_difficulty()
            elif action == "controls":
                game.sound_manager.play("menu_click")
                self.state = STATE_CONTROLS
            elif action == "resume":
                game.sound_manager.play("menu_click")
                self.state = STATE_PLAYING
                game.sound_manager.resume_music()
            elif action == "menu":
                game.sound_manager.play("menu_click")
                game.sound_manager.stop_music()
                self.state = STATE_MENU
            elif action == "quit":
                game.running = False
            break

    def draw(self, screen, fonts, game):
        mouse_pos = pygame.mouse.get_pos()
        if self.state == STATE_MENU:
            self._draw_menu(screen, fonts, game.high_score, mouse_pos)
        elif self.state == STATE_CONTROLS:
            self._draw_controls(screen, fonts, mouse_pos)
        elif self.state == STATE_PAUSED:
            self._draw_pause(screen, fonts, mouse_pos)
        elif self.state == STATE_SHOP:
            self._draw_shop(screen, fonts, game, mouse_pos)
        elif self.state == STATE_GAME_OVER:
            self._draw_game_over(screen, fonts, game, mouse_pos)

    def _draw_overlay(self, screen, color):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
        overlay.fill(color)
        screen.blit(overlay, (0, 0))

    def _draw_menu(self, screen, fonts, high_score, mouse_pos):
        self._draw_overlay(screen, COLOR_MENU_OVERLAY)
        center_x = SCREEN_WIDTH // 2

        title = fonts["title"].render("LEFT 2 SURVIVE", True, COLOR_ACCENT)
        screen.blit(title, title.get_rect(center=(center_x, MENU_TITLE_Y)))

        record = fonts["hud"].render(
            f"Лучший рекорд: {high_score}", True, COLOR_WARNING
        )
        screen.blit(record, record.get_rect(center=(center_x, MENU_RECORD_Y)))

        for button in self.menu_buttons:
            button.draw(screen, fonts["button"], mouse_pos)

    def _draw_controls(self, screen, fonts, mouse_pos):
        self._draw_overlay(screen, COLOR_MENU_OVERLAY)
        center_x = SCREEN_WIDTH // 2

        title = fonts["subtitle"].render("Правила и управление", True, COLOR_ACCENT)
        screen.blit(title, title.get_rect(center=(center_x, 75)))

        lines = [
            "WASD / Стрелки - перемещение по арене",
            "Мышь + ЛКМ - прицеливание и стрельба на 360°",
            "R - перезарядка (автомат: 30, дробовик: 2)",
            "B - открыть магазин улучшений за очки",
            "ESC / P - пауза игры",
            "Аптечка лечит +30 HP, дробовик даёт выстрел веером",
            "На 6-й волне выходит босс Гаргантюа!",
        ]
        for idx, text in enumerate(lines):
            surf = fonts["hud"].render(text, True, COLOR_TEXT)
            screen.blit(surf, surf.get_rect(center=(center_x, 145 + idx * 42)))

        for button in self.controls_buttons:
            button.draw(screen, fonts["button"], mouse_pos)

    def _draw_pause(self, screen, fonts, mouse_pos):
        self._draw_overlay(screen, COLOR_PAUSE_OVERLAY)
        center_x = SCREEN_WIDTH // 2
        title = fonts["title"].render("ПАУЗА", True, COLOR_WARNING)
        screen.blit(title, title.get_rect(center=(center_x, 180)))

        for button in self.pause_buttons:
            button.draw(screen, fonts["button"], mouse_pos)

    def _draw_shop(self, screen, fonts, game, mouse_pos):
        self._draw_overlay(screen, COLOR_PAUSE_OVERLAY)
        center_x = SCREEN_WIDTH // 2

        title = fonts["title"].render("МАГАЗИН", True, COLOR_ACCENT)
        screen.blit(title, title.get_rect(center=(center_x, 115)))

        balance = fonts["hud"].render(
            f"Доступно очков: {game.coins}   |   Бонус урона: +{game.player.damage_bonus}",
            True,
            COLOR_WARNING,
        )
        screen.blit(balance, balance.get_rect(center=(center_x, 170)))

        for button in self.shop_buttons:
            button.draw(screen, fonts["button"], mouse_pos)

    def _draw_game_over(self, screen, fonts, game, mouse_pos):
        self._draw_overlay(screen, COLOR_PAUSE_OVERLAY)
        center_x = SCREEN_WIDTH // 2

        title = fonts["title"].render("GAME OVER", True, COLOR_DANGER)
        screen.blit(title, title.get_rect(center=(center_x, 170)))

        score_surf = fonts["subtitle"].render(
            f"Счёт: {game.score}   (Волна {game.wave})", True, COLOR_TEXT
        )
        screen.blit(score_surf, score_surf.get_rect(center=(center_x, 240)))

        record_surf = fonts["hud"].render(
            f"Рекорд: {game.high_score}", True, COLOR_WARNING
        )
        screen.blit(record_surf, record_surf.get_rect(center=(center_x, 290)))

        for button in self.game_over_buttons:
            button.draw(screen, fonts["button"], mouse_pos)