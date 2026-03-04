"""
constants.py – Global constants for Quoridor.
"""

# --------------- Grid ---------------
GRID_SIZE = 9          # 9×9 board
CELL_SIZE = 64         # pixels per cell
WALL_THICKNESS = 8     # pixels for walls drawn between cells
GAP = WALL_THICKNESS   # spacing between cells = wall thickness

# --------------- Window ---------------
BOARD_ORIGIN_X = 40    # left padding for the board
BOARD_ORIGIN_Y = 60    # top padding for the board
BOARD_PX = GRID_SIZE * CELL_SIZE + (GRID_SIZE - 1) * GAP
HUD_WIDTH = 220        # right-side panel width
WINDOW_WIDTH = BOARD_ORIGIN_X * 2 + BOARD_PX + HUD_WIDTH
WINDOW_HEIGHT = BOARD_ORIGIN_Y + BOARD_PX + 40
FPS = 60

# --------------- Players ---------------
P1_START = (8, 4)
P1_GOAL_ROW = 0
P2_START = (0, 4)
P2_GOAL_ROW = 8
WALLS_PER_PLAYER = 10

# --------------- Colours (R, G, B) ---------------
COLOR_BG          = (30,  30,  35)
COLOR_CELL        = (50,  50,  58)
COLOR_CELL_HOVER  = (65,  65,  75)
COLOR_GRID_LINE   = (40,  40,  48)
COLOR_LEGAL_MOVE  = (100, 220, 130, 140)   # semi-transparent green
COLOR_P1          = (70,  160, 255)         # blue
COLOR_P2          = (255, 100, 100)         # red
COLOR_P1_WALL     = (100, 180, 255)         # lighter blue for walls
COLOR_P2_WALL     = (255, 130, 130)         # lighter red for walls
COLOR_WALL        = (220, 200, 140)         # gold / tan (fallback)
COLOR_WALL_PREVIEW = (220, 200, 140, 100)  # ghost
COLOR_WALL_ILLEGAL = (255, 60,  60,  140)  # red ghost
COLOR_TEXT         = (230, 230, 230)
COLOR_TEXT_DIM     = (140, 140, 140)
COLOR_WIN_OVERLAY  = (0,   0,   0,   180)
COLOR_HIGHLIGHT    = (255, 255, 100, 80)

# --------------- Menu / Dialog ---------------
COLOR_MENU_BG       = (25,  25,  30)
COLOR_MENU_BTN      = (60,  60,  70)
COLOR_MENU_BTN_HOV  = (80,  80,  95)
COLOR_MENU_BTN_TEXT = (230, 230, 230)
COLOR_DIALOG_BG     = (0,   0,   0,   200)
COLOR_DIALOG_BOX    = (50,  50,  60)
COLOR_BTN_YES       = (60, 160, 100)
COLOR_BTN_YES_HOV   = (80, 190, 120)
COLOR_BTN_NO        = (180, 60,  60)
COLOR_BTN_NO_HOV    = (210, 80,  80)

# --------------- Fonts ---------------
FONT_SIZE_HUD   = 18
FONT_SIZE_TITLE = 28
FONT_SIZE_WIN   = 48
FONT_SIZE_SMALL = 14
FONT_SIZE_MENU  = 22
FONT_SIZE_MENU_TITLE = 52

# --------------- AI ---------------
AI_MOVE_DELAY_MS = 400  # delay before AI moves so it feels natural
