"""
game.py – Game state: players, walls, turns, victory.
"""

import random
from dataclasses import dataclass, field
from typing import Set, Tuple, Optional

from quoridor.constants import (
    P1_START, P2_START, P1_GOAL_ROW, P2_GOAL_ROW, WALLS_PER_PLAYER,
)


@dataclass
class Wall:
    """A wall occupying two segments.

    *row, col* identify the top-left cell of the 2×2 block the wall
    spans.  *orientation* is ``'H'`` (horizontal) or ``'V'`` (vertical).
    *owner* is the player index (0 or 1) who placed the wall.

    Horizontal wall at (r, c):
        blocks  (r,c)↔(r+1,c)  and  (r,c+1)↔(r+1,c+1)
    Vertical wall at (r, c):
        blocks  (r,c)↔(r,c+1)  and  (r+1,c)↔(r+1,c+1)
    """
    row: int
    col: int
    orientation: str  # 'H' or 'V'
    owner: int = 0    # 0 = player 1, 1 = player 2

    def __hash__(self):
        return hash((self.row, self.col, self.orientation))

    def __eq__(self, other):
        return (self.row, self.col, self.orientation) == (other.row, other.col, other.orientation)


@dataclass
class Player:
    """A player on the board."""
    row: int
    col: int
    goal_row: int
    walls_left: int = WALLS_PER_PLAYER


class GameState:
    """Complete mutable state of a Quoridor game."""

    def __init__(self):
        self.game_mode: str = "pvp"       # "pvp", "ai", or "aivai"
        self.ai_level: int = 1            # 1=Easy, 2=Medium, 3=Hard
        self.reset()

    # ---- public API ------------------------------------------------
    def reset(self):
        """Reset to initial state."""
        self.players = [
            Player(row=P1_START[0], col=P1_START[1], goal_row=P1_GOAL_ROW),
            Player(row=P2_START[0], col=P2_START[1], goal_row=P2_GOAL_ROW),
        ]
        self.walls: Set[Wall] = set()
        self.current_player: int = random.randint(0, 1)
        self.winner: Optional[int] = None  # None while game is ongoing

    @property
    def active_player(self) -> Player:
        return self.players[self.current_player]

    @property
    def opponent(self) -> Player:
        return self.players[1 - self.current_player]

    @property
    def is_ai_turn(self) -> bool:
        """True when it's the AI's turn."""
        if self.game_mode == "aivai":
            return True
        return self.game_mode == "ai" and self.current_player == 1

    def switch_turn(self):
        self.current_player = 1 - self.current_player

    def check_victory(self) -> bool:
        """Check whether the player who just moved has won.

        Sets *self.winner* and returns ``True`` if a player reached
        their goal row.
        """
        for idx, p in enumerate(self.players):
            if p.row == p.goal_row:
                self.winner = idx
                return True
        return False

    def move_pawn(self, row: int, col: int):
        """Move the current player's pawn and check victory."""
        p = self.active_player
        p.row = row
        p.col = col
        if not self.check_victory():
            self.switch_turn()

    def place_wall(self, wall: Wall):
        """Place a wall, decrement walls, and switch turn."""
        wall.owner = self.current_player
        self.walls.add(wall)
        self.active_player.walls_left -= 1
        self.switch_turn()
