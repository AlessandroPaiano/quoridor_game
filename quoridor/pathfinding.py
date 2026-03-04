"""
pathfinding.py – BFS to verify that every player still has a path to
their goal row after a wall is placed.
"""

from collections import deque
from typing import TYPE_CHECKING

from quoridor.constants import GRID_SIZE

if TYPE_CHECKING:
    from quoridor.game import GameState, Player


def _neighbours(row: int, col: int):
    """Yield orthogonal neighbours within bounds."""
    for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        nr, nc = row + dr, col + dc
        if 0 <= nr < GRID_SIZE and 0 <= nc < GRID_SIZE:
            yield nr, nc


def is_blocked(state: "GameState", r1: int, c1: int, r2: int, c2: int) -> bool:
    """Return True if a wall blocks the move from (r1,c1) to (r2,c2).

    Only call for orthogonally adjacent cells.
    """
    for w in state.walls:
        if w.orientation == "H":
            # Horizontal wall at (wr, wc) blocks vertical movement:
            #   (wr,wc)↔(wr+1,wc)  and  (wr,wc+1)↔(wr+1,wc+1)
            if _blocks_h(w.row, w.col, r1, c1, r2, c2):
                return True
        else:
            # Vertical wall at (wr, wc) blocks horizontal movement:
            #   (wr,wc)↔(wr,wc+1)  and  (wr+1,wc)↔(wr+1,wc+1)
            if _blocks_v(w.row, w.col, r1, c1, r2, c2):
                return True
    return False


def _blocks_h(wr: int, wc: int, r1: int, c1: int, r2: int, c2: int) -> bool:
    """Does horizontal wall at (wr,wc) block move (r1,c1)->(r2,c2)?"""
    # The move must be vertical (same column, rows differ by 1)
    if c1 != c2:
        return False
    top, bot = min(r1, r2), max(r1, r2)
    # Wall sits between row wr and wr+1, covering columns wc and wc+1
    if top == wr and bot == wr + 1:
        if c1 == wc or c1 == wc + 1:
            return True
    return False


def _blocks_v(wr: int, wc: int, r1: int, c1: int, r2: int, c2: int) -> bool:
    """Does vertical wall at (wr,wc) block move (r1,c1)->(r2,c2)?"""
    # The move must be horizontal (same row, cols differ by 1)
    if r1 != r2:
        return False
    left, right = min(c1, c2), max(c1, c2)
    # Wall sits between col wc and wc+1, covering rows wr and wr+1
    if left == wc and right == wc + 1:
        if r1 == wr or r1 == wr + 1:
            return True
    return False


def has_path(state: "GameState", player: "Player") -> bool:
    """BFS: is there at least one path from *player*'s current position
    to any cell in their goal row?"""
    goal_row = player.goal_row
    start = (player.row, player.col)
    visited = {start}
    queue = deque([start])
    while queue:
        r, c = queue.popleft()
        if r == goal_row:
            return True
        for nr, nc in _neighbours(r, c):
            if (nr, nc) not in visited and not is_blocked(state, r, c, nr, nc):
                visited.add((nr, nc))
                queue.append((nr, nc))
    return False
