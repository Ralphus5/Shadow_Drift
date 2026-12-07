from imports import *

# --- VISUALS ---
# display
WINDOW_WIDTH: int = 1280 
WINDOW_HEIGHT: int = 720
WINDOW_CENTER = (WINDOW_WIDTH/2, WINDOW_HEIGHT/2)
BASE_RESOLUTION = (WINDOW_WIDTH, WINDOW_HEIGHT)
FPS: Annotated[int, (25-120)] = 60

# menu
MENU_GRAVITY: int = 981

# colors
COLORS: dict[str, str] = {'score_rectangle_phase': "#70C1FF",
            'score_shadow_rectangle_phase': "#000000",
         'score_arrow_phase': "#000000",
            'score_shadow_arrow_phase': "#FFFFFF",
         'score_icicle_phase': "#000000",
            'score_shadow_icicle_phase': "#FFFFFF",
         'score_jellyfish_phase': "#0037FF",
            'score_shadow_jellyfish_phase': "#FFFFFF",
         'score_saw_blade_phase': "#0037FF",
            'score_shadow_saw_blade_phase': "#000000",
         'score_rocket_phase': "#0037FF",
            'score_shadow_rocket_phase': "#FFFFFF",
         'score_asteroid_phase': "#0037FF",
            'score_shadow_asteroid_phase': "#FFFFFF",
         'score_spike_ball_phase': "#0037FF",
            'score_shadow_spike_ball_phase': "#FFFFFF",
         'score_spike_block_phase': "#0037FF",
            'score_shadow_spike_block_phase': "#000000",
         'score_poison_cloud_phase': "#0037FF",
            'score_shadow_poison_cloud_phase': "#FFFFFF",
         'score_coconut_phase': "#0037FF",
            'score_shadow_coconut_phase': "#000000",
         'score_music_note_phase': "#0037FF",
            'score_shadow_music_note_phase': "#000000",
         'score_shadow_guardian_phase': "#7B2087",
            'score_shadow_shadow_guardian_phase': "#FFFFFF",
         'score_rotten_shadow_phase': "#228B22",
            'score_shadow_rotten_shadow_phase': "#FFFFFF",
            'blue_player_glow': "#0066FF81",
            'red_player_glow': "#FF000081",
         'game_over_text': "#C90E0E",
         'start_screen_bg': "#11121F",
         'settings_bg': "#11121F",
         'credits_bg': "#11121F",
            'title_text': "#2D0BEE",
            'start_hint': '#2D0BEE',
            'credits_hint': "#FFFFFF",
         'clickable_text_buttons': "#FFFFFF",
         'clickable_text_buttons_hovered': '#2D0BEE',
         'settings_headers': "#70C1FF",
         'key_binding_prompt': "#BB08DB",
         'quit_prompt_rect': "#11121F",
         'quit_prompt_rect_outline': "#000000",
         'quit_prompt_heading': "#70C1FF",
            'effect_text_shadow': "#FFFFFF",
            'apple_effect_text': "#ea0808",
            'blueberry_effect_text': "#2639db",
            'banana_effect_text': "#efe508",
            'chili_effect_text': "#953333",
            'grapes_effect_text': "#8D53AA",
            'pear_effect_text': "#99e550",
         '250_rectangle_shot_effect_text': "#119329",
         '300_rectangle_shot_effect_text': "#d700ff",
         '350_rectangle_shot_effect_text': "#fff200",
         '400_rectangle_shot_effect_text': "#ff0000",
         'arrow_shot_effect_text': "#6d423a",
         'icicle_shot_effect_text': "#70c4f5",
         'jellyfish_shot_effect_text': "#6492E0",
         'sawblade_shot_effect_text': "#9996a2",
         'rocket_shot_effect_text': "#ea0404",
         'asteroid_shot_effect_text': "#857c73",
         'spikeball_shot_effect_text': "#131312",
         'spikeblock_shot_effect_text': "#9badb7",
         'poisoncloud_shot_effect_text': "#abc632",
         'coconut_shot_effect_text': "#B5562A",
         'musicnote_shot_effect_text': "#000000",
            'blue_banana_trail': "#1E3AC8FF",
            'red_banana_trail': "#CA0909FF",
         'credits_header': "#70C1FF",
         'credits_name': "#FFFFFF",
            'quit_icon_text': "#FB0000",
            'play_icon_text': "#00D512",
            'settings_icon_text':"#7E7E7E",
         'shadow_guardian_health_bar': "#FF0000",
         'shadow_guardian_health_bar_damage': "#FFF700",
         'shadow_guardian_health_bar_border': "#FFFFFF",
         'shadow_guardian_name': "#7B2087",
         'shadow_guardian_name_shadow': "#DD00FF",
            'rotten_shadow_health_bar': "#FF0000",
            'rotten_shadow_health_bar_damage': "#FFF700",
            'rotten_shadow_health_bar_border': "#FFFFFF",
            'rotten_shadow_name': "#228B22",
            'rotten_shadow_name_shadow': "#7CFC00"}

# font sizes
TITLE_FONT_SIZE: int = 140
SCORE_FONT_SIZE: int = 35
GAME_OVER_FONT_SIZE: int = 150
GAME_OVER_SCORE_FONT_SIZE: int = 23
GAME_OVER_HINT_FONT_SIZE: int = 23
START_HINT_FONT_SITZE: int = 23
CREDITS_HINT_FONT_SITZE: int = 23
SETTINGS_HEADERS_FONT_SIZE: int = 50
SETTINGS_TEXTS_FONT_SIZE: int = 35
QUIT_PROMPT_HEADING_FONT_SIZE: int = 40
QUIT_PROMPT_OPTIONS_FONT_SIZE: int = 45
CREDITS_BUTTON_FONT_SIZE: int = 30
FRUIT_PICKUP_MESSAGES_FONT_SIZE: int = 35
CREDITS_HEADER_FONT_SIZE: int = 70
CREDITS_NAME_FONT_SIZE: int = 45
ICON_TEXTS_FONT_SIZE: int = 20
SHADOW_GUARDIAN_NAME_FONT_SIZE: int = 50
ROTTEN_SHADOW_NAME_FONT_SIZE: int = 50

# quit prompt window
QUIT_RECT_WIDTH: int = 850
QUIT_RECT_HEIGHT: int = 330
QUIT_RECT_ROUNDING: int = 5
QUIT_RECT_OUTLINE_THICKNESS: int = 4

# animations
TITLE_FLICKER_SPEED: Annotated[float, (1-6)] = 5
MAX_FLICKER_INT: Annotated[int, (188-255)] = 255
MIN_FLICKER_INT: Annotated[int, (60-160)] = 100
FADE_TO_BLACK_SMOOTHNESS: int = 600
FADE_TO_BLACK_DURATION: float = 0.6
PHASE_CHANGE_FADE_DURATION: float = 0.75
GAME_OVER_FADE_DURATION: float = 1.6
PLAYER_EXPLOSION_SPEED: float = 0.85
SHADOW_GUARDIAN_EXPLOSION_SPEED: float = 0.7
ROTTEN_SHADOW_EXPLOSION_SPEED: float = 0.7
PLAYER_BLACK_FADE_SPEED: Annotated[float, (0-10)] = 7.5
EFFECT_TEXT_DURATION: float = 1.0
EFFECT_TEXT_RISE_SPEED: float = 65.0 # pixels / second
BANANA_TRAIL_LIFETIME: float = 0.53
ROTTEN_SHADOW_ENRAGE_FLASH_SPEED: float = 16.0
LIGHTNING_DURATION: float = 1.8
LIGHTNING_BOLT_CHANCE_PER_FRAME: float = 0.007
FIREBALL_ANIMATION_SPEED: float = 0.4

# backgrounds
BACKGROUND_FRAME_INTERVALL: float = 0.06
BACKGROUND_SCROLLABILITIES: dict[str, str | None] = {'rectangle': 'right',
                                              'arrow': 'left',
                                              'icicle': None,
                                              'jellyfish': None,
                                              'saw_blade': None,
                                              'rocket': None,
                                              'asteroid': None,
                                              'spike_ball': None,
                                              'spike_block': None,
                                              'poison_cloud': None,
                                              'coconut': None,
                                              'music_note': None,
                                              'shadow_guardian': None,
                                              'rotten_shadow': None}

# ----- AUDIO -----
# user volume settings
MASTER_VOLUME: Annotated[float, (0-1)] = 1
MUSIC_VOLUME: Annotated[float, (0-1)] = 1
SFX_VOLUME: Annotated[float, (0-1)] = 1

# game music volumes
MUSIC_FADE_IN_ON_GAME_START: int = 1000 # milliseconds
MUSIC_FADE_OUT_ON_GAME_START: int = 450 # milliseconds
GAME_OVER_TRACK_VOLUME: Annotated[float, (0-1)] = 0.25
CREDITS_TRACK_VOLUME: Annotated[float, (0-1)] = 0.7
RECTANGLE_TRACK_VOLUME: Annotated[float, (0-1)] = 0.8
ARROW_TRACK_VOLUME: Annotated[float, (0-1)] = 0.8
ICICLE_TRACK_VOLUME: Annotated[float, (0-1)] = 0.8
JELLYFISH_TRACK_VOLUME: Annotated[float, (0-1)] = 0.8
SAW_BLADE_TRACK_VOLUME: Annotated[float, (0-1)] = 0.8
ROCKET_TRACK_VOLUME: Annotated[float, (0-1)] = 0.8
ASTEROID_TRACK_VOLUME: Annotated[float, (0-1)] = 0.8
SPIKE_BALL_TRACK_VOLUME: Annotated[float, (0-1)] = 0.8
SPIKE_BLOCK_TRACK_VOLUME: Annotated[float, (0-1)] = 0.8
POISON_CLOUD_TRACK_VOLUME: Annotated[float, (0-1)] = 0.8
COCONUT_TRACK_VOLUME: Annotated[float, (0-1)] = 0.8
MUSIC_NOTE_TRACK_VOLUME: Annotated[float, (0-1)] = 0.8
SHADOW_GUARDIAN_TRACK_VOLUME: Annotated[float, (0-1)] = 0.4
ROTTEN_SHADOW_TRACK_VOLUME: Annotated[float, (0-1)] = 1.0
ROTTEN_SHADOW_DEFEATED_JINGLE_VOLUME: Annotated[float, (0-1)] = 1.0

# menu sound volumes
MENU_HOVER_SOUND_VOLUME: Annotated[float, (0-1)] = 0.4
MENU_SELECT_SOUND_VOLUME: Annotated[float, (0-1)] = 0.7
TITLE_FLASH_SOUND_VOLUME: Annotated[float, (0-1)] = 0.6

# gameplay sound volumes
USING_CONTROLLER_SOUND_VOLUME: Annotated[float, (0-1)] = 1.0 # unaffected by in-game settings
COIN_PICKUP_SOUND_VOLUME: Annotated[float, (0-1)] = 1.0
EAT_FRUIT_SOUND_VOLUME: Annotated[float, (0-1)] = 0.85
DAMAGE_SOUND_VOLUME: Annotated[float, (0-1)] = 0.8
BUFF_END_SOUND_VOLUME: Annotated[float, (0-1)] = 0.8
DEATH_SOUND_VOLUME: Annotated[float, (0-1)] = 0.6
GAME_OVER_SOUND_VOLUME: Annotated[float, (0-1)] = 1.0
PHASE_SWITCH_SOUND_VOLUME: Annotated[float, (0-1)] = 0.7
RECORD_SOUND_VOLUME: Annotated[float, (0-1)] = 1.0
ABILITY_SOUND_VOLUME: Annotated[float, (0-1)] = 1.0
DASH_SOUND_VOLUME: Annotated[float, (0-1)] = 1.0
SHOOT_SOUND_VOLUME: Annotated[float, (0-1)] = 0.5
SHADOW_GUARDIAN_GROWL_SOUND_VOLUME: Annotated[float, (0-1)] = 1.0
SHADOW_GUARDIAN_HURT_SOUND_VOLUME: Annotated[float, (0-1)] = 0.4
ENERGY_BALL_SHOT_SOUND_VOLUME: Annotated[float, (0-1)] = 0.8
SHADOW_GUARDIAN_DEATH_SOUND_VOLUME: Annotated[float, (0-1)] = 1
ROTTEN_SHADOW_GROWL_SOUND_VOLUME: Annotated[float, (0-1)] = 0.7
ROTTEN_SHADOW_HURT_SOUND_VOLUME: Annotated[float, (0-1)] = 0.7
ROTTEN_SHADOW_DEATH_SOUND_VOLUME: Annotated[float, (0-1)] = 1.0
THUNDER_SOUND_VOLUME: Annotated[float, (0-1)] = 1.0
LASER_CHARGE_SOUND_VOLUME: Annotated[float, (0-1)] = 0.75
LASER_SHOOT_SOUND_VOLUME: Annotated[float, (0-1)] = 0.75
FIREBALL_BLOCK_SOUND_VOLUME: Annotated[float, (0-1)] = 0.9


# ----- GAMEPLAY -----
STATS: dict = {'score': 0, 'record': 0}
SCORE_UPDATE_TIME: int = 3000 #ms

# player
PLAYER_IFRAMES_DURATION: float = 1.2 # seconds
DEFAULT_PLAYER_SPEED: int = 280
ONE_LIFE_PLAYER_SPEED: int = 330
PLAYER_ABILITY_DURATION: float = 1.6 # seconds
PLAYER_ABILITY_COOLDOWN: float = 15.0 # seconds
DASH_DURATION: float = 0.12 # seconds (also determines dash distance)
DASH_SPEED: float = 1600
DASH_COOLDOWN: float = 0.2 # seconds

# coins
COIN_SPAWNS_PER_MINUTE: float = 14.00
COIN_SPAWN_JITTER: tuple[float, float] = (0.15, 1.85)
COIN_POINTS: int = 2
COIN_SPEED_RANGE: tuple[int, int] = (100, 220)
COIN_FRAME_INTERVALL: float = 0.04

# fruits
FRUIT_SPAWNS_PER_MINUTE: float = 4.2
FRUIT_SPAWN_JITTER: tuple[float, float] = (0.5, 1.5)
FRUITS_SPAWN_PROBABILITIES: dict[str, float] = {'apple': 0.8, 'blueberry': 0.4, 'banana': 0.5, 'chili': 0.25, 'grapes': 0.4, 'pear': 0.2}
FRUIT_SPEED_RANGE: tuple[int, int] = (100, 220)
APPLE_POINTS: int = 10
BANANA_SPEED_BOOST: int = 160
BANANA_BOOST_DURATION: float = 25.0
FIRE_POWER_DURATION: float = 25.0
FIREBALL_SHOOT_COOLDOWN: float = 0.55
FIRE_BALL_SPEED: int = 620
POINTS_FOR_OBSTACLE_SHOOT: int = 2

# --- phases ---
PHASE_PROBABILITIES: dict[str, float] = {'arrow': 1.0, 'icicle': 1.0, 'jellyfish': 1.0, 'saw_blade': 1.0, 'rocket': 0.9, 'asteroid': 1.0, 'spike_ball': 1.0, 'spike_block': 1.0, 'poison_cloud': 0.9, 'coconut': 1.0, 'music_note': 1.0}

PHASE_END_POINTS: dict[str, int] = {'rectangle': 10, 'arrow': 15, 'icicle': 15, 'jellyfish': 15, 'saw_blade': 15, 'rocket': 30, 'asteroid': 15, 'spike_ball': 15, 'spike_block': 15, 'poison_cloud': 15, 'coconut': 15, 'music_note': 15, 'shadow_guardian': 200, 'rotten_shadow': 300}

# sub-phase durations
FIRST_OBSTACLE_PHASE_END: int = 10
SECOND_OBSTACLE_PHASE_END: int = 25
THIRD_OBSTACLE_PHASE_END: int = 40
FOURTH_OBSTACLE_PHASE_END: int = 60

# rectangle phase
RECTANGLE_SPAWN_TIME: float = 0.8 # seconds
RECTANGLE_SPEEDS: tuple[int, int, int, int] = (280, 350, 420, 500)
RECTANGLE_SPAWN_RATE_FACTORS: tuple[float, float, float] = (1.2, 1.4, 1.6)
RECTANGLE_BACKGROUND_SPEEDS: tuple[int, int, int, int] = (80, 95, 110, 125)
RECTANGLE_SUB_PHASE_SPAWN_WEIGHTS: tuple[list[float], ...] = ([1, 0.8, 0.6, 0.4], [0.8, 0.7, 0.7, 0.6], [0.6, 0.6, 0.8, 0.8], [0.4, 0.5, 0.9, 1])

# arrow phase
ARROW_PHASE_DELAY: float = 1.0
ARROW_SUB_PHASE_DURATION: int = 10
ARROW_SINGLES_SPAWN_TIME: float = 0.3
ARROW_COLUMN_SPAWN_TIME: float = 3.4
ARROW_COLUMN_SPAWN_HEIGHTS: tuple[int, ...] = (20, 260)
ARROW_SPEEDS: tuple[int, int, int, int] = (340, 350, 360, 370)
ARROW_SPAWN_RATE_FACTORS: tuple[float, float, float] = (1.2, 1.4, 1.6)
ARROW_BACKGROUND_SPEEDS: tuple[int, int, int, int] = (75, 90, 105, 120)

# icicle phase
ICICLE_PHASE_DELAY: float = 1.0
ICICLE_SPAWN_TIME: float = 0.195 # seconds
ICICLE_SPEEDS: tuple[int, int, int, int] = (200, 250, 300, 350)
ICICLE_SPAWN_RATE_FACTORS: tuple[float, float, float] = (1.15, 1.2, 1.25)

# jellyfish phase
JELLYFISH_PHASE_DELAY: float = 1.0
JELLYFISH_SPAWN_TIME: float = 0.265
JELLYFISH_SPEEDS: tuple[int, int, int, int] = (150, 180, 210, 240)
JELLYFISH_GLOW_RADIUS: int = 175
JELLYFISH_GLOW_FREQUENCY: float = 1.5
JELLYFISH_FRAME_INTERVALL: int = 50

# saw blade phase
SAW_BLADE_PHASE_DELAY: float = 1.5
SAW_BLADE_SPAWN_TIME: float = 0.465 # seconds
SAW_BLADE_SPEEDS: tuple[int, int, int, int] = (400, 480, 560, 640)
SAW_BLADE_ROTATION_SPEEDS: tuple[int, int, int, int] = (-190, -230, -270, -320)
SAW_BLADE_SPAWN_RATE_FACTORS: tuple[float, float, float] = (1.2, 1.4, 1.6)

# rocket phase
ROCKET_PHASE_DELAY: float = 2.0
ROCKET_SPAWN_TIME: float = 0.275 # seconds
ROCKET_SPEEDS: tuple[int, int, int, int] = (600, 700, 800, 900)
ROCKET_SPAWN_RATE_FACTORS: tuple[float, float, float] = (1.2, 1.4, 1.6)

# asteroid phase
ASTEROID_PHASE_DELAY: float = 1.0
ASTEROID_SPAWN_TIME: float = 0.355 # seconds
ASTEROID_SPEEDS: tuple[int, int, int, int] = (200, 230, 260, 290)

# spike ball phase
SPIKE_BALL_PHASE_DELAY: float = 1.0
SPIKE_BALL_SPAWN_TIME: float = 0.465 # seconds
SPIKE_BALL_SPEEDS: tuple[int, int, int, int] = (250, 300, 350, 400)
SPIKE_BALL_ROTATION_SPEEDS: tuple[int, int, int, int] = (170, 190, 210, 230)

# spike block phase
SPIKE_BLOCK_PHASE_DELAY: float = 1.0
SPIKE_BLOCK_SPAWN_TIME: float = 0.365 # seconds
SPIKE_BLOCK_SPEEDS: tuple[int, int, int, int] = (180, 200, 220, 240)

# poison cloud phase
POISON_CLOUD_DELAY: float = 1.0
POISON_CLOUD_SPAWN_TIME: float = 0.37 # seconds
POISON_CLOUD_SPEEDS: tuple[int, int, int, int] = (120, 140, 160, 180)
POISON_CLOUD_SPAWN_RATE_FACTORS: tuple[float, float, float] = (1.2, 1.4, 1.6)

# coconut phase
COCONUT_PHASE_DELAY: float = 1.0
COCONUT_SPAWN_TIME: float = 0.28 # seconds
COCONUT_SPEEDS: tuple[int, int, int, int] = (420, 470, 510, 540)
COCONUT_SPAWN_RATE_FACTORS: tuple[float, float, float] = (1.1, 1.15, 1.2)

# music note phase
MUSIC_NOTE_PHASE_DELAY: float = 1.0
MUSIC_NOTE_SPAWN_TIME: float = 0.4 # seconds
MUSIC_NOTE_SPEEDS: tuple[int, int, int, int] = (330, 360, 390, 420)
MUSIC_NOTE_SPAWN_RATE_FACTORS: tuple[float, float, float] = (1.2, 1.4, 1.6)

# --- BOSSES ---
BOSS_HEALTH_BAR_HEIGHT: int = 26
BOSS_HEALTH_BAR_LENGTH: int = 900
BOSS_HEALTH_CHANGE_SPEED: float = 0.06

# shadow guardian phase
SHADOW_GUARDIAN_PHASE_START_POINTS: int = 500
SHADOW_GUARDIAN_DAMAGE_PER_SHOT: int = 1
SHADOW_GUARDIAN_HEALTH: int = 40
SHADOW_GUARDIAN_SPEED: int = 170
SHADOW_GUARDIAN_SPEED_DURING_SUMMON: int = 70
SHADOW_GUARDIAN_STATE_DURATIONS: dict[str, int] = {'transition': 1, 'follow_player': 5, 'summon_saw_blades': 8, 'summon_asteroids': 8, 'shoot_energy_ball': 7}
SHADOW_GUARDIAN_SAW_BLADE_SPAWN_DURATION: float = 0.38
SHADOW_GUARDIAN_SAW_BLADE_SPEED: int = 360
SHADOW_GUARDIAN_ASTEROID_SPAWN_DURATION: float =  0.4
SHADOW_GUARDIAN_ASTEROID_SPEED: int = 240
DARK_ENERGY_BALL_SPEED: int = 200
DART_ENERGY_BALL_LIFE_TIME: float = 8.0 # seconds
DARK_ENERGY_BALL_GLOW_RADIUS: int = 200
SHADOW_GUARDIAN_PHASE_END_DURATION: float = 3.0 # seconds

# rotten shadow phase
ROTTEN_SHADOW_PHASE_START_POINTS: int = 1200
ROTTEN_SHADOW_DAMAGE_PER_SHOT: int = 1
ROTTEN_SHADOW_HEALTH: int = 34
ROTTEN_SHADOW_SPEED: int = 210
ROTTEN_SHADOW_SPEED_DURING_ACTION: int = 120
SECOND_PHASE_SPEED_MULTIPLIER: float = 1.3
ROTTEN_SHADOW_STATE_DURATIONS: dict[str, int] = {'transition': 1, 'follow_player': 6, 'shoot_fireballs': 10, 'shoot_radial_fireballs': 5, 'laser': 10}
ROTTEN_SHADOW_PHASE_END_DURATION: float = 3.0 # seconds
ROTTEN_SHADOW_FIREBALL_INTERVAL_1: float = 1.2 # seconds
ROTTEN_SHADOW_FIREBALL_INTERVAL_2: float = 0.85 # seconds
ROTTEN_SHADOW_RADIAL_FIREBALL_INTERVAL: float = 0.8 # seconds
ROTTEN_SHADOW_RADIAL_FIREBALL_COUNT_1: int = 10
ROTTEN_SHADOW_RADIAL_FIREBALL_COUNT_2: int = 15
ROTTEN_SHADOW_DASH_SPEED: int = 1500
ROTTEN_SHADOW_DASH_CHANCE_PER_FRAME_1: float = 0.0035
ROTTEN_SHADOW_DASH_CHANCE_PER_FRAME_2: float = 0.006
ROTTEN_SHADOW_DASH_DURATION: float = 0.08 # seconds
# rotten shadow laser
DASH_DISTANCE_THRESHOLD: int = 450
ROTTEN_SHADOW_LASER_CHARGE_TIME_1: float = 1.3     # seconds
ROTTEN_SHADOW_LASER_CHARGE_TIME_2: float = 1.1     # seconds
ROTTEN_SHADOW_LASER_DURATION_1: float = 0.7        # seconds
ROTTEN_SHADOW_LASER_DURATION_2: float = 0.3        # seconds
ROTTEN_SHADOW_LASER_WIDTH: int = 100
ROTTEN_SHADOW_PHASE_END_DURATION: float = 7.2 # seconds


# --- DEFAULT KEY BINDINGS ---
KEY_BINDINGS: dict[str, int] = {'move_left': pygame.K_a,
                               'move_right': pygame.K_d,
                               'move_up': pygame.K_w,
                               'move_down': pygame.K_s,
                               'ability': pygame.K_SPACE,
                               'dash': pygame.K_RETURN,
                               'shoot_up': pygame.K_UP,
                               'shoot_down': pygame.K_DOWN,
                               'shoot_right': pygame.K_RIGHT,
                               'shoot_left': pygame.K_LEFT,
                               'fullscreen': pygame.K_F11}

# --- CONTROLLER ---
CONTROLLER_DEADZONE: float = 0.3
PAD_AXIS_MOVE_X: int = 0    # left stick horizontal
PAD_AXIS_MOVE_Y: int = 1    # left stick vertical
PAD_AXIS_SHOOT_X: int = 2   # right stick horizontal
PAD_AXIS_SHOOT_Y: int = 3   # right stick vertical
PAD_A_BUTTON: int = 0
PAD_B_BUTTON: int = 1
PAD_X_BUTTON: int = 2
PAD_Y_BUTTON: int = 3
PAD_HOME_BUTTON: int = 5
PAD_SELECT_BUTTON: int = 4
PAD_START_BUTTON: int = 6
PAD_LEFT_SHOULDER_BUTTON: int = 9
PAD_RIGHT_SHOULDER_BUTTON: int = 10
PAD_D_PAD_UP: int = 11
PAD_D_PAD_DOWN: int = 12
PAD_D_PAD_LEFT: int = 13
PAD_D_PAD_RIGHT: int = 14
PAD_LEFT_JOYSTICK: int = 7
PAD_RIGHT_JOYSTICK: int = 8