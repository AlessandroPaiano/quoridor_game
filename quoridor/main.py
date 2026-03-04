"""
main.py – Entry point and game loop for Quoridor.

Scenes:  MENU → GAME (with optional DIALOG overlays)

Run with:  python -m quoridor.main
"""

import sys
import pygame

from quoridor.constants import (
    WINDOW_WIDTH, WINDOW_HEIGHT, FPS,
    FONT_SIZE_HUD, FONT_SIZE_TITLE, FONT_SIZE_WIN,
    FONT_SIZE_SMALL, FONT_SIZE_MENU, FONT_SIZE_MENU_TITLE,
    AI_MOVE_DELAY_MS,
)
from quoridor.game import GameState, Wall
from quoridor.rules import legal_pawn_moves, can_place_wall
from quoridor.ai import ai_choose_action
from quoridor.render import (
    draw_board, draw_menu, draw_dialog,
    build_menu_buttons, build_dialog_buttons,
    cell_at_pixel, wall_anchor_at_pixel,
    set_flipped, get_flipped,
)


def main():
    pygame.init()
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption("Quoridor")
    clock = pygame.time.Clock()

    fonts = {
        "hud":        pygame.font.SysFont("Segoe UI", FONT_SIZE_HUD),
        "title":      pygame.font.SysFont("Segoe UI", FONT_SIZE_TITLE, bold=True),
        "win":        pygame.font.SysFont("Segoe UI", FONT_SIZE_WIN, bold=True),
        "small":      pygame.font.SysFont("Segoe UI", FONT_SIZE_SMALL),
        "menu":       pygame.font.SysFont("Segoe UI", FONT_SIZE_MENU),
        "menu_title": pygame.font.SysFont("Segoe UI", FONT_SIZE_MENU_TITLE, bold=True),
    }

    state = GameState()

    # ---- Scene / UI state ----
    scene = "menu"            # "menu" or "game"
    menu_phase = "mode"       # "mode" or "difficulty"
    menu_buttons = build_menu_buttons("mode")

    # Game UI state
    selected = False
    wall_mode = False
    wall_orientation = "H"
    legal_moves = set()

    # Dialog state
    dialog_active = False
    dialog_message = ""
    dialog_action = None      # callable to run on "Sì"
    dialog_buttons = build_dialog_buttons()

    # AI timing
    ai_timer = 0              # countdown in ms before AI acts

    def _reset_ui():
        nonlocal selected, wall_mode, legal_moves
        selected = False
        wall_mode = False
        legal_moves = set()

    def _request_dialog(message: str, action):
        nonlocal dialog_active, dialog_message, dialog_action
        dialog_active = True
        dialog_message = message
        dialog_action = action

    def _close_dialog():
        nonlocal dialog_active, dialog_message, dialog_action
        dialog_active = False
        dialog_message = ""
        dialog_action = None

    def _go_to_menu():
        nonlocal scene, menu_phase, menu_buttons, ai_timer
        scene = "menu"
        menu_phase = "mode"
        menu_buttons = build_menu_buttons("mode")
        ai_timer = 0
        set_flipped(False)
        _reset_ui()
        _close_dialog()

    def _start_game():
        nonlocal scene, ai_timer
        state.reset()
        scene = "game"
        ai_timer = 0
        _reset_ui()

    running = True
    while running:
        dt = clock.tick(FPS)
        mx, my = pygame.mouse.get_pos()

        # ============================================================
        #  MENU SCENE
        # ============================================================
        if scene == "menu":
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                    break
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    for btn in menu_buttons:
                        if btn.rect.collidepoint(mx, my):
                            if menu_phase == "mode":
                                if btn.value == "pvp":
                                    state.game_mode = "pvp"
                                    _start_game()
                                elif btn.value == "ai":
                                    menu_phase = "difficulty"
                                    menu_buttons = build_menu_buttons("difficulty")
                                elif btn.value == "aivai":
                                    state.game_mode = "aivai"
                                    state.ai_level = 3  # max difficulty
                                    _start_game()
                            elif menu_phase == "difficulty":
                                state.game_mode = "ai"
                                state.ai_level = btn.value
                                _start_game()
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    if menu_phase == "difficulty":
                        menu_phase = "mode"
                        menu_buttons = build_menu_buttons("mode")

            draw_menu(screen, fonts, (mx, my), menu_phase, menu_buttons)
            pygame.display.flip()
            continue

        # ============================================================
        #  GAME SCENE
        # ============================================================

        # --- Dialog overlay (handles events first) ---
        if dialog_active:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                    break
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    _close_dialog()
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    for btn in dialog_buttons:
                        if btn.rect.collidepoint(mx, my):
                            if btn.value:  # "Sì"
                                if dialog_action:
                                    dialog_action()
                            _close_dialog()
            # Draw game underneath, then dialog on top
            _draw_game_frame(screen, state, legal_moves, selected,
                             wall_mode, wall_orientation, mx, my, fonts)
            draw_dialog(screen, fonts, dialog_message, (mx, my), dialog_buttons)
            pygame.display.flip()
            continue

        # --- AI turn ---
        if state.winner is None and state.is_ai_turn:
            ai_timer += dt
            if ai_timer >= AI_MOVE_DELAY_MS:
                ai_timer = 0
                action_type, action_val = ai_choose_action(state)
                if action_type == "move":
                    state.move_pawn(action_val[0], action_val[1])
                elif action_type == "wall":
                    state.place_wall(action_val)
            # Still draw the board while waiting
            _draw_game_frame(screen, state, legal_moves, selected,
                             wall_mode, wall_orientation, mx, my, fonts)
            pygame.display.flip()
            continue

        # --- Wall preview ---
        wall_preview = None
        wall_legal = None
        if wall_mode and state.winner is None:
            anchor = wall_anchor_at_pixel(mx, my, wall_orientation)
            if anchor is not None:
                wall_preview = Wall(row=anchor[0], col=anchor[1],
                                    orientation=wall_orientation)
                wall_legal = can_place_wall(state, wall_preview)

        # --- Events ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                break

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    selected = False
                    wall_mode = False
                    legal_moves = set()

                elif event.key == pygame.K_n:
                    _reset_ui()
                    _request_dialog("Nuova partita?",
                                    lambda: (state.reset(), _reset_ui()))

                elif event.key == pygame.K_m:
                    _reset_ui()
                    _request_dialog("Tornare al menù?", _go_to_menu)

                elif event.key == pygame.K_f:
                    set_flipped(not get_flipped())

                elif event.key == pygame.K_w and state.winner is None and state.game_mode != "aivai":
                    wall_mode = not wall_mode
                    selected = False
                    legal_moves = set()

                elif event.key == pygame.K_r and wall_mode:
                    wall_orientation = "V" if wall_orientation == "H" else "H"

            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if state.winner is not None or state.game_mode == "aivai":
                    continue

                if wall_mode:
                    if wall_preview is not None and wall_legal:
                        state.place_wall(wall_preview)
                else:
                    cell = cell_at_pixel(mx, my)
                    if cell is None:
                        continue
                    if not selected:
                        p = state.active_player
                        if cell == (p.row, p.col):
                            selected = True
                            legal_moves = legal_pawn_moves(state,
                                                          state.current_player)
                    else:
                        if cell in legal_moves:
                            state.move_pawn(cell[0], cell[1])
                            selected = False
                            legal_moves = set()
                        else:
                            selected = False
                            legal_moves = set()

        # --- Draw ---
        _draw_game_frame(screen, state, legal_moves, selected,
                         wall_mode, wall_orientation, mx, my, fonts,
                         wall_preview=wall_preview, wall_legal=wall_legal)
        pygame.display.flip()

    pygame.quit()
    sys.exit()


def _draw_game_frame(screen, state, legal_moves, selected,
                     wall_mode, wall_orientation, mx, my, fonts,
                     wall_preview=None, wall_legal=None):
    """Helper to draw one complete game frame."""
    # Compute wall preview if not passed (used when drawing under dialog)
    if wall_mode and state.winner is None and wall_preview is None:
        from quoridor.render import wall_anchor_at_pixel as _wap
        anchor = _wap(mx, my, wall_orientation)
        if anchor is not None:
            wall_preview = Wall(row=anchor[0], col=anchor[1],
                                orientation=wall_orientation)
            wall_legal = can_place_wall(state, wall_preview)

    draw_board(screen, state, legal_moves, selected,
               wall_mode, wall_orientation,
               (mx, my), wall_legal, wall_preview, fonts)


if __name__ == "__main__":
    main()
