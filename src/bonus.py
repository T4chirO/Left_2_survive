import pygame
from settings import BONUS_LIFETIME_MS, BONUS_SIZE, IMAGES_DIR


class Bonus(pygame.sprite.Sprite):
    def __init__(self, x, y, bonus_type, created_at_ms):
        super().__init__()
        self.bonus_type = bonus_type
        self.created_at_ms = created_at_ms

        filename = (
            "bonus_medkit.png"
            if bonus_type == "medkit"
            else "bonus_shotgun.png"
        )
        path = IMAGES_DIR / filename
        raw_image = pygame.image.load(str(path)).convert_alpha()
        self.image = pygame.transform.smoothscale(
            raw_image, (BONUS_SIZE, BONUS_SIZE)
        )
        self.rect = self.image.get_rect(center=(x, y))

    def update(self, game_time_ms):
        if game_time_ms - self.created_at_ms >= BONUS_LIFETIME_MS:
            self.kill()