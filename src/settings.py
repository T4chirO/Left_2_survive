from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
IMAGES_DIR = BASE_DIR / "assets" / "images"
SOUNDS_DIR = BASE_DIR / "assets" / "sounds"
HIGH_SCORE_FILE = BASE_DIR / "high_score.json"

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60
WINDOW_TITLE = "Left 2 Survive"

STATE_MENU = "menu"
STATE_CONTROLS = "controls"
STATE_PLAYING = "playing"
STATE_PAUSED = "paused"
STATE_SHOP = "shop"
STATE_GAME_OVER = "game_over"

COLOR_BG = (18, 22, 30)
COLOR_FLOOR_TINT = (0, 0, 0, 75)
COLOR_MENU_OVERLAY = (10, 14, 22, 195)
COLOR_PAUSE_OVERLAY = (10, 12, 18, 175)
COLOR_TEXT = (240, 245, 255)
COLOR_MUTED_TEXT = (180, 190, 210)
COLOR_ACCENT = (0, 220, 150)
COLOR_WARNING = (255, 195, 65)
COLOR_DANGER = (255, 80, 90)
COLOR_HP_BG = (55, 60, 75)
COLOR_HP_FILL = (0, 220, 150)
COLOR_HP_LOW = (255, 80, 90)
COLOR_BOSS_FILL = (220, 60, 80)
COLOR_BUTTON = (36, 44, 60)
COLOR_BUTTON_HOVER = (54, 68, 92)
COLOR_BUTTON_BORDER = (90, 115, 150)
COLOR_BULLET_PLAYER = (255, 230, 100)
COLOR_BULLET_FIRE = (80, 200, 255)

DIAGONAL_FACTOR = 0.7071
SPRITE_UP_OFFSET_DEG = 90
FLOOR_TILE_SIZE = 200

PLAYER_SIZE = 48
PLAYER_SPEED = 5
PLAYER_MAX_HP = 100
PLAYER_LOW_HP = 20
PLAYER_ENEMY_HITBOX_RATIO = 0.5
BULLET_ENEMY_HITBOX_RATIO = 0.72
PLAYER_FLAME_HITBOX_RATIO = 0.6
PLAYER_INVULN_MS = 800
BLINK_INTERVAL_MS = 100
MUZZLE_OFFSET = 24
LOW_HP_BREATH_INTERVAL_MS = 7500

WEAPONS = {
    "rifle": {
        "cooldown_ms": 160,
        "mag_size": 30,
        "reload_ms": 1400,
        "pellets": 1,
        "spread_deg": 0,
        "damage": 1,
        "bullet_speed": 12,
        "bullet_radius": 4,
    },
    "shotgun": {
        "cooldown_ms": 580,
        "mag_size": 2,
        "reload_ms": 1100,
        "pellets": 5,
        "spread_deg": 24,
        "damage": 1,
        "bullet_speed": 11,
        "bullet_radius": 5,
    },
}

SHOTGUN_DURATION_MS = 12000
SHOP_SHOTGUN_DURATION_MS = 15000
MEDKIT_HEAL_AMOUNT = 30
BONUS_SIZE = 34
BONUS_DROP_CHANCE = 0.25
MEDKIT_WEIGHT = 0.65
BONUS_LIFETIME_MS = 10000

SHOP_PRICE_MEDKIT = 40
SHOP_PRICE_SHOTGUN = 60
SHOP_PRICE_DAMAGE = 120
SHOP_DAMAGE_STEP = 1

ENEMY_SPAWN_MARGIN = 50
INITIAL_SPAWN_DELAY_MS = 1500
MIN_SPAWN_DELAY_MS = 450
SPAWN_DELAY_STEP_MS = 100
WAVE_DURATION_MS = 15000
FAST_ENEMY_UNLOCK_WAVE = 2
TANK_ENEMY_UNLOCK_WAVE = 3
BOSS_WAVE = 6
BOSS_WARNING_MS = 3200
ZOMBIE_ROAR_CHANCE = 0.35

ENEMY_TYPES = {
    "basic": {
        "size": 50,
        "speed": 2.5,
        "hp": 3,
        "damage": 15,
        "score": 10,
        "image": "enemy_basic.png",
    },
    "fast": {
        "size": 40,
        "speed": 4.5,
        "hp": 1,
        "damage": 10,
        "score": 15,
        "image": "enemy_fast.png",
    },
    "tank": {
        "size": 160,
        "speed": 1.15,
        "hp": 12,
        "damage": 25,
        "score": 35,
        "image": "enemy_tank.png",
    },
}

GARGANTUA_SIZE = 500
GARGANTUA_HP = 200
GARGANTUA_SPEED = 1.2
GARGANTUA_CHARGE_SPEED = 2.4
GARGANTUA_DAMAGE = 25
GARGANTUA_SCORE = 250
GARGANTUA_CHASE_MS = 3500
GARGANTUA_CHARGE_MS = 1100
GARGANTUA_FIRE_MS = 2200
GARGANTUA_FIRE_RATE_MS = 160
GARGANTUA_FIRE_SPEED = 6.5
GARGANTUA_FIRE_DAMAGE = 12
GARGANTUA_FIRE_RADIUS = 7
GARGANTUA_FIRE_SPREAD_DEG = 16
GARGANTUA_STEP_INTERVAL_MS = 550

DIFFICULTIES = {
    "easy": {
        "label": "Лёгкий",
        "hp_mult": 0.8,
        "speed_mult": 0.85,
        "damage_mult": 0.75,
        "spawn_mult": 1.2,
    },
    "normal": {
        "label": "Средний",
        "hp_mult": 1.0,
        "speed_mult": 1.0,
        "damage_mult": 1.0,
        "spawn_mult": 1.0,
    },
    "hard": {
        "label": "Сложный",
        "hp_mult": 1.35,
        "speed_mult": 1.15,
        "damage_mult": 1.5,
        "spawn_mult": 0.5,
    },
}
DIFFICULTY_ORDER = ("easy", "normal", "hard")

MUSIC_FILE = (
    "bg_music.mp3"
)
MUSIC_VOLUME = 0.35
SFX_VOLUME = 0.6
GARGANTUA_FIRE_VOLUME = 0.25
MENU_MUSIC_FILE = "Game menu sound.mp3"
MENU_MUSIC_VOLUME = 0.35

SOUND_FILES = {
    "menu_click": "Sound of buttons in the menu .mp3",
    "rifle_shot": "The sound of a machine gun shot .wav",
    "rifle_reload": "The sound of a machine gun reloading .wav",
    "shotgun_shot": "The sound of a shotgun blast.wav",
    "shotgun_reload": "Shotgun reload sound .wav",
    "pickup_shotgun": "Weapon pickup sound .wav",
    "pickup_medkit": "The sound of using a first aid kit.mp3",
    "player_hurt": "The sound of taking damage.wav",
    "low_hp_warn": "Low HP warning sound .mp3",
    "low_hp_breath": "The sound of shortness of breath with low HP.wav",
    "player_death": "player death sound.mp3",
    "zombie_roar": "The sound of a zombie roaring.wav",
    "zombie_death": "The sound of a normal zombie dying .mp3",
    "fast_death": "The sound of a headcrab dying.mp3",
    "tank_attack": "The sound of a tank attack.mp3",
    "tank_death": "The sound of a tank being killed.mp3",
    "gargantua_intro": "Gargantua's roar before appearing .wav",
    "gargantua_step_1": "Gargantua's Steps 1.wav",
    "gargantua_step_2": "Gargantua's Steps 2.wav",
    "gargantua_step_3": "Gargantua's Steps 3.wav",
    "gargantua_roar": "Gargantua's Roar .wav",
    "gargantua_fire": "Gargantua's flamethrower sound .wav",
    "gargantua_death": "Gargantua boss death sound .wav",
}

FONT_SMALL_SIZE = 20
FONT_HUD_SIZE = 24
FONT_BUTTON_SIZE = 28
FONT_SUBTITLE_SIZE = 34
FONT_TITLE_SIZE = 54

HUD_PADDING = 16
HP_BAR_WIDTH = 210
HP_BAR_HEIGHT = 18
HP_BAR_Y = 42
HUD_INFO_Y = 68
HUD_WEAPON_Y = 94
HUD_SHOP_Y = 118

BOSS_BAR_WIDTH = 360
BOSS_BAR_HEIGHT = 18
BOSS_BAR_Y = SCREEN_HEIGHT - 36

BUTTON_WIDTH = 340
BUTTON_HEIGHT = 50
BUTTON_RADIUS = 10
BUTTON_BORDER_WIDTH = 2
BUTTON_GAP = 16
MENU_TITLE_Y = 120
MENU_RECORD_Y = 175
MENU_START_Y = 235