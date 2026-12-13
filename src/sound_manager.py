import random
import pygame
from settings import (
    GARGANTUA_FIRE_MS,
    GARGANTUA_FIRE_VOLUME,
    MENU_MUSIC_FILE,
    MENU_MUSIC_VOLUME,
    MUSIC_FILE,
    MUSIC_VOLUME,
    SFX_VOLUME,
    SOUND_FILES,
    SOUNDS_DIR,
)


class SoundManager:
    def __init__(self):
        self.sounds = {}
        self.mixer_ready = False
        self.current_music_mode = None
        try:
            pygame.mixer.init()
            self.mixer_ready = True
        except pygame.error:
            return

        for key, filename in SOUND_FILES.items():
            path = SOUNDS_DIR / filename
            if path.exists():
                try:
                    sound = pygame.mixer.Sound(str(path))
                    volume = (
                        GARGANTUA_FIRE_VOLUME
                        if key == "gargantua_fire"
                        else SFX_VOLUME
                    )
                    sound.set_volume(volume)
                    self.sounds[key] = sound
                except pygame.error:
                    pass

    def play(self, key):
        sound = self.sounds.get(key)
        if sound is None:
            return
        if key == "gargantua_fire":
            sound.play(maxtime=GARGANTUA_FIRE_MS)
        else:
            sound.play()

    def play_random_step(self):
        step_keys = ["gargantua_step_1", "gargantua_step_2", "gargantua_step_3"]
        available = [k for k in step_keys if k in self.sounds]
        if available:
            self.sounds[random.choice(available)].play()

    def _play_music_file(self, filename, volume, mode):
        if not self.mixer_ready:
            return
        if self.current_music_mode == mode and pygame.mixer.music.get_busy():
            return
        music_path = SOUNDS_DIR / filename
        if music_path.exists():
            try:
                pygame.mixer.music.load(str(music_path))
                pygame.mixer.music.set_volume(volume)
                pygame.mixer.music.play(-1)
                self.current_music_mode = mode
            except pygame.error:
                pass

    def play_menu_music(self):
        self._play_music_file(MENU_MUSIC_FILE, MENU_MUSIC_VOLUME, "menu")

    def play_game_music(self):
        self._play_music_file(MUSIC_FILE, MUSIC_VOLUME, "game")

    def pause_music(self):
        if self.mixer_ready:
            pygame.mixer.music.pause()

    def resume_music(self):
        if self.mixer_ready:
            pygame.mixer.music.unpause()

    def stop_music(self):
        if self.mixer_ready:
            pygame.mixer.music.stop()
        self.current_music_mode = None