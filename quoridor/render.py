"""
render.py – All pygame drawing routines for Quoridor.
Includes: board, HUD, main menu, confirmation dialogs.
Supports 180° board rotation via the *flipped* flag.
"""

import pygame
from typing import Optional, Set, Tuple, List, TYPE_CHECKING

from quoridor.constants import *

if TYPE_CHECKING:
    from quoridor.game import GameState, Wall


# ------------------------------------------------------------------ #
#  Global flip flag (toggled by main.py)                              #
# ------------------------------------------------------------------ #

_board_flipped = False


def set_flipped(flipped: bool):
    global _board_flipped
    _board_flipped = flipped


def get_flipped() -> bool:
    return _board_flipped


# ------------------------------------------------------------------ #
#  Geometry helpers                                                   #
# ------------------------------------------------------------------ #

def _flip_cell(row: int, col: int) -> Tuple[int, int]:
    """Apply 180° rotation if flipped."""
    if _board_flipped:
        return (GRID_SIZE - 1 - row, GRID_SIZE - 1 - col)
    return (row, col)


def _flip_wall(wall_row: int, wall_col: int, orientation: str) -> Tuple[int, int]:
    """Apply 180° rotation to wall anchor if flipped."""
    if _board_flipped:
        if orientation == "H":
            return (GRID_SIZE - 2 - wall_row, GRID_SIZE - 2 - wall_col)
        else:  # "V"
            return (GRID_SIZE - 2 - wall_row, GRID_SIZE - 2 - wall_col)
    return (wall_row, wall_col)


def _cell_rect(row: int, col: int) -> pygame.Rect:
    """Return the pixel Rect for a board cell (after optional flip)."""
    dr, dc = _flip_cell(row, col)
    x = BOARD_ORIGIN_X + dc * (CELL_SIZE + GAP)
    y = BOARD_ORIGIN_Y + dr * (CELL_SIZE + GAP)
    return pygame.Rect(x, y, CELL_SIZE, CELL_SIZE)


def _cell_rect_raw(row: int, col: int) -> pygame.Rect:
    """Return the pixel Rect for a board cell (NO flip — for hit-testing)."""
    x = BOARD_ORIGIN_X + col * (CELL_SIZE + GAP)
    y = BOARD_ORIGIN_Y + row * (CELL_SIZE + GAP)
    return pygame.Rect(x, y, CELL_SIZE, CELL_SIZE)


def _wall_rect(wall_row: int, wall_col: int, orientation: str) -> pygame.Rect:
    """Return the pixel Rect for a wall (after optional flip)."""
    fr, fc = _flip_wall(wall_row, wall_col, orientation)
    if orientation == "H":
        x = BOARD_ORIGIN_X + fc * (CELL_SIZE + GAP)
        y = BOARD_ORIGIN_Y + (fr + 1) * (CELL_SIZE + GAP) - GAP
        w = 2 * CELL_SIZE + GAP
        h = GAP
    else:  # "V"
        x = BOARD_ORIGIN_X + (fc + 1) * (CELL_SIZE + GAP) - GAP
        y = BOARD_ORIGIN_Y + fr * (CELL_SIZE + GAP)
        w = GAP
        h = 2 * CELL_SIZE + GAP
    return pygame.Rect(x, y, w, h)


def _wall_rect_raw(wall_row: int, wall_col: int, orientation: str) -> pygame.Rect:
    """Return the pixel Rect for a wall (NO flip — for hit-testing)."""
    if orientation == "H":
        x = BOARD_ORIGIN_X + wall_col * (CELL_SIZE + GAP)
        y = BOARD_ORIGIN_Y + (wall_row + 1) * (CELL_SIZE + GAP) - GAP
        w = 2 * CELL_SIZE + GAP
        h = GAP
    else:
        x = BOARD_ORIGIN_X + (wall_col + 1) * (CELL_SIZE + GAP) - GAP
        y = BOARD_ORIGIN_Y + wall_row * (CELL_SIZE + GAP)
        w = GAP
        h = 2 * CELL_SIZE + GAP
    return pygame.Rect(x, y, w, h)


# ------------------------------------------------------------------ #
#  Board drawing                                                      #
# ------------------------------------------------------------------ #

def draw_board(surface: pygame.Surface, state: "GameState",
               legal_moves: Set[Tuple[int, int]],
               selected: bool,
               wall_mode: bool,
               wall_orientation: str,
               mouse_pos: Tuple[int, int],
               wall_legal: Optional[bool],
               wall_preview: Optional["Wall"],
               fonts: dict):
    """Master draw call – renders the game board and HUD."""
    surface.fill(COLOR_BG)

    _draw_cells(surface, state, legal_moves, selected)
    _draw_walls(surface, state)
    if wall_mode and wall_preview is not None:
        _draw_wall_preview(surface, wall_preview, wall_legal, state)
    _draw_pawns(surface, state)
    _draw_hud(surface, state, wall_mode, wall_orientation, fonts)

    if state.winner is not None:
        _draw_win_overlay(surface, state, fonts)


def _draw_cells(surface: pygame.Surface, state: "GameState",
                legal_moves: Set[Tuple[int, int]], selected: bool):
    for r in range(GRID_SIZE):
        for c in range(GRID_SIZE):
            rect = _cell_rect(r, c)
            pygame.draw.rect(surface, COLOR_CELL, rect, border_radius=4)
            if selected and (r, c) in legal_moves:
                s = pygame.Surface((rect.w, rect.h), pygame.SRCALPHA)
                s.fill(COLOR_LEGAL_MOVE)
                surface.blit(s, rect.topleft)


def _draw_walls(surface: pygame.Surface, state: "GameState"):
    """Draw all placed walls in the color of the player who placed them."""
    for w in state.walls:
        rect = _wall_rect(w.row, w.col, w.orientation)
        color = COLOR_P1_WALL if w.owner == 0 else COLOR_P2_WALL
        pygame.draw.rect(surface, color, rect, border_radius=3)


def _draw_wall_preview(surface: pygame.Surface, wall: "Wall",
                       legal: Optional[bool], state: "GameState"):
    """Draw a ghost wall where the mouse is pointing, in player's color."""
    rect = _wall_rect(wall.row, wall.col, wall.orientation)
    s = pygame.Surface((rect.w, rect.h), pygame.SRCALPHA)
    if legal:
        base = COLOR_P1_WALL if state.current_player == 0 else COLOR_P2_WALL
        color = (*base, 120)
    else:
        color = COLOR_WALL_ILLEGAL
    s.fill(color)
    surface.blit(s, rect.topleft)


def _draw_pawns(surface: pygame.Surface, state: "GameState"):
    colors = [COLOR_P1, COLOR_P2]
    for idx, player in enumerate(state.players):
        rect = _cell_rect(player.row, player.col)
        center = rect.center
        radius = CELL_SIZE // 2 - 6
        pygame.draw.circle(surface, colors[idx], center, radius)
        pygame.draw.circle(surface, (255, 255, 255), center, radius // 2, 2)


def _draw_hud(surface: pygame.Surface, state: "GameState",
              wall_mode: bool, wall_orientation: str, fonts: dict):
    hud_x = BOARD_ORIGIN_X + BOARD_PX + 20
    y = BOARD_ORIGIN_Y

    font_title = fonts["title"]
    font_hud = fonts["hud"]
    font_small = fonts["small"]

    # Title
    surface.blit(font_title.render("QUORIDOR", True, COLOR_TEXT), (hud_x, y))
    y += 40

    # Mode label
    if state.game_mode == "aivai":
        mode_label = "IA vs IA (Difficile)"
    elif state.game_mode == "ai":
        level_names = {1: "Facile", 2: "Medio", 3: "Difficile"}
        mode_label = f"vs IA ({level_names[state.ai_level]})"
    else:
        mode_label = "PvP Locale"
    surface.blit(font_small.render(mode_label, True, COLOR_TEXT_DIM), (hud_x, y))
    y += 22

    # Current turn
    if state.game_mode == "aivai" and state.winner is None:
        turn_label = f"IA {state.current_player + 1} gioca..."
        turn_color = COLOR_P1 if state.current_player == 0 else COLOR_P2
    elif state.is_ai_turn and state.winner is None:
        turn_label = "Turno: IA..."
        turn_color = COLOR_P2
    else:
        turn_label = f"Turno: Giocatore {state.current_player + 1}"
        turn_color = COLOR_P1 if state.current_player == 0 else COLOR_P2
    surface.blit(font_hud.render(turn_label, True, turn_color), (hud_x, y))
    y += 30

    # Walls remaining
    for idx, p in enumerate(state.players):
        color = COLOR_P1 if idx == 0 else COLOR_P2
        if state.game_mode == "aivai":
            name = f"IA {idx + 1}"
        else:
            name = "P1" if idx == 0 else ("IA" if state.game_mode == "ai" else "P2")
        label = f"{name} muri: {p.walls_left}"
        surface.blit(font_hud.render(label, True, color), (hud_x, y))
        y += 24
    y += 10

    # Mode indicator
    if state.game_mode != "aivai":
        if wall_mode:
            mode_text = f"Modalità MURO ({wall_orientation})"
            surface.blit(font_hud.render(mode_text, True, COLOR_WALL), (hud_x, y))
        else:
            surface.blit(font_hud.render("Modalità PEDINA", True, COLOR_TEXT_DIM), (hud_x, y))
    y += 30

    # Flip indicator
    if _board_flipped:
        surface.blit(font_small.render("Vista RUOTATA", True, (255, 200, 80)), (hud_x, y))
        y += 20
    else:
        y += 20

    # Controls
    controls = [
        "F  – Ruota vista 180°",
    ]
    if state.game_mode != "aivai":
        controls.extend([
            "W  – Muro on/off",
            "R  – Ruota muro",
            "ESC – Annulla",
        ])
    controls.extend([
        "N  – Nuova partita",
        "M  – Menù principale",
    ])
    for line in controls:
        surface.blit(font_small.render(line, True, COLOR_TEXT_DIM), (hud_x, y))
        y += 20


def _draw_win_overlay(surface: pygame.Surface, state: "GameState", fonts: dict):
    overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
    overlay.fill(COLOR_WIN_OVERLAY)
    surface.blit(overlay, (0, 0))

    winner = state.winner
    color = COLOR_P1 if winner == 0 else COLOR_P2
    if state.game_mode == "aivai":
        text = f"IA {winner + 1} VINCE!"
    elif state.game_mode == "ai" and winner == 1:
        text = "L'IA VINCE!"
    else:
        text = f"Giocatore {winner + 1} VINCE!"
    t = fonts["win"].render(text, True, color)
    rect = t.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 - 20))
    surface.blit(t, rect)

    sub = fonts["hud"].render("Premi N per nuova partita", True, COLOR_TEXT)
    rect2 = sub.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2 + 30))
    surface.blit(sub, rect2)


# ------------------------------------------------------------------ #
#  Main Menu                                                          #
# ------------------------------------------------------------------ #

class MenuButton:
    """A clickable rectangular button for the menu."""
    def __init__(self, rect: pygame.Rect, label: str, value):
        self.rect = rect
        self.label = label
        self.value = value


def draw_menu(surface: pygame.Surface, fonts: dict,
              mouse_pos: Tuple[int, int], phase: str,
              buttons: List[MenuButton]):
    """Draw the main menu screen."""
    surface.fill(COLOR_MENU_BG)

    # Title
    title = fonts["menu_title"].render("QUORIDOR", True, COLOR_TEXT)
    tr = title.get_rect(center=(WINDOW_WIDTH // 2, 80))
    surface.blit(title, tr)

    # Subtitle
    if phase == "mode":
        sub = fonts["hud"].render("Scegli la modalità di gioco", True, COLOR_TEXT_DIM)
    else:
        sub = fonts["hud"].render("Scegli la difficoltà dell'IA", True, COLOR_TEXT_DIM)
    sr = sub.get_rect(center=(WINDOW_WIDTH // 2, 130))
    surface.blit(sub, sr)

    # Buttons
    for btn in buttons:
        hovered = btn.rect.collidepoint(mouse_pos)
        color = COLOR_MENU_BTN_HOV if hovered else COLOR_MENU_BTN
        pygame.draw.rect(surface, color, btn.rect, border_radius=8)
        pygame.draw.rect(surface, COLOR_TEXT_DIM, btn.rect, width=2, border_radius=8)
        lbl = fonts["menu"].render(btn.label, True, COLOR_MENU_BTN_TEXT)
        lr = lbl.get_rect(center=btn.rect.center)
        surface.blit(lbl, lr)


def build_menu_buttons(phase: str) -> List[MenuButton]:
    """Create MenuButton objects for the given menu phase."""
    cx = WINDOW_WIDTH // 2
    btn_w, btn_h = 260, 54
    if phase == "mode":
        items = [
            ("Giocatore vs Giocatore", "pvp"),
            ("Giocatore vs IA", "ai"),
            ("IA vs IA (Spettatore)", "aivai"),
        ]
        start_y = 180
    else:
        items = [
            ("Facile", 1),
            ("Medio", 2),
            ("Difficile", 3),
        ]
        start_y = 180

    buttons = []
    for i, (label, value) in enumerate(items):
        r = pygame.Rect(0, 0, btn_w, btn_h)
        r.center = (cx, start_y + i * 72)
        buttons.append(MenuButton(r, label, value))
    return buttons


# ------------------------------------------------------------------ #
#  Confirmation dialog                                                #
# ------------------------------------------------------------------ #

class DialogButton:
    """A button inside a confirmation dialog."""
    def __init__(self, rect: pygame.Rect, label: str, value: bool,
                 color, hover_color):
        self.rect = rect
        self.label = label
        self.value = value
        self.color = color
        self.hover_color = hover_color


def draw_dialog(surface: pygame.Surface, fonts: dict,
                message: str, mouse_pos: Tuple[int, int],
                buttons: List[DialogButton]):
    """Draw a modal confirmation dialog over the current screen."""
    overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
    overlay.fill(COLOR_DIALOG_BG)
    surface.blit(overlay, (0, 0))

    box_w, box_h = 400, 180
    box = pygame.Rect(0, 0, box_w, box_h)
    box.center = (WINDOW_WIDTH // 2, WINDOW_HEIGHT // 2)
    pygame.draw.rect(surface, COLOR_DIALOG_BOX, box, border_radius=12)
    pygame.draw.rect(surface, COLOR_TEXT_DIM, box, width=2, border_radius=12)

    msg = fonts["hud"].render(message, True, COLOR_TEXT)
    mr = msg.get_rect(center=(box.centerx, box.y + 50))
    surface.blit(msg, mr)

    for btn in buttons:
        hovered = btn.rect.collidepoint(mouse_pos)
        c = btn.hover_color if hovered else btn.color
        pygame.draw.rect(surface, c, btn.rect, border_radius=8)
        lbl = fonts["hud"].render(btn.label, True, COLOR_MENU_BTN_TEXT)
        lr = lbl.get_rect(center=btn.rect.center)
        surface.blit(lbl, lr)


def build_dialog_buttons() -> List[DialogButton]:
    """Yes / No buttons for a confirmation dialog."""
    cx = WINDOW_WIDTH // 2
    cy = WINDOW_HEIGHT // 2 + 40
    btn_w, btn_h = 110, 42
    gap = 20
    yes_rect = pygame.Rect(0, 0, btn_w, btn_h)
    yes_rect.center = (cx - btn_w // 2 - gap // 2, cy)
    no_rect = pygame.Rect(0, 0, btn_w, btn_h)
    no_rect.center = (cx + btn_w // 2 + gap // 2, cy)
    return [
        DialogButton(yes_rect, "Sì", True, COLOR_BTN_YES, COLOR_BTN_YES_HOV),
        DialogButton(no_rect, "No", False, COLOR_BTN_NO, COLOR_BTN_NO_HOV),
    ]


# ------------------------------------------------------------------ #
#  Coordinate helpers used by main.py                                 #
#  These use RAW (unflipped) rects for pixel hit-testing,             #
#  then return logical (flipped) coordinates.                         #
# ------------------------------------------------------------------ #

def cell_at_pixel(mx: int, my: int) -> Optional[Tuple[int, int]]:
    """Return the LOGICAL (row, col) of the cell under pixel (mx, my)."""
    for r in range(GRID_SIZE):
        for c in range(GRID_SIZE):
            # The cell at logical (r,c) is drawn at _cell_rect(r,c)
            # which already applies the flip.  So we hit-test against
            # the *drawn* position and return the *logical* coords.
            if _cell_rect(r, c).collidepoint(mx, my):
                return (r, c)
    return None


def wall_anchor_at_pixel(mx: int, my: int, orientation: str) -> Optional[Tuple[int, int]]:
    """Return the LOGICAL wall anchor (row, col) closest to the mouse."""
    best = None
    best_dist = float("inf")
    for r in range(8):
        for c in range(8):
            rect = _wall_rect(r, c, orientation)
            cx, cy = rect.centerx, rect.centery
            dist = (mx - cx) ** 2 + (my - cy) ** 2
            if dist < best_dist:
                best_dist = dist
                best = (r, c)
    if best is not None:
        rect = _wall_rect(best[0], best[1], orientation)
        expanded = rect.inflate(CELL_SIZE, CELL_SIZE)
        if expanded.collidepoint(mx, my):
            return best
    return None
