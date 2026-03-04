"""
rules.py – Move and wall validation for Quoridor.
"""

from typing import Set, Tuple, TYPE_CHECKING

from quoridor.constants import GRID_SIZE
from quoridor.pathfinding import is_blocked, has_path

if TYPE_CHECKING:
    from quoridor.game import GameState, Wall, Player


# ------------------------------------------------------------------ #
#  Pawn movement                                                      #
# ------------------------------------------------------------------ #

def legal_pawn_moves(state: "GameState", player_idx: int) -> Set[Tuple[int, int]]:
    """Return the set of cells the given player can move to.

    Handles:
    * Normal 1-step orthogonal moves.
    * Jumping over the opponent (straight).
    * Diagonal jumps when the straight jump is blocked by a wall or
      the board edge.
    """
    player = state.players[player_idx]
    opp = state.players[1 - player_idx]
    pr, pc = player.row, player.col
    opr, opc = opp.row, opp.col
    moves: Set[Tuple[int, int]] = set()

    for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        nr, nc = pr + dr, pc + dc
        # Out of bounds
        if not (0 <= nr < GRID_SIZE and 0 <= nc < GRID_SIZE):
            continue
        # Wall blocks this direction
        if is_blocked(state, pr, pc, nr, nc):
            continue

        if (nr, nc) != (opr, opc):
            # Normal move – adjacent cell is empty
            moves.add((nr, nc))
        else:
            # Adjacent cell is occupied by opponent → try jump
            jr, jc = nr + dr, nc + dc  # straight jump destination
            if (0 <= jr < GRID_SIZE and 0 <= jc < GRID_SIZE
                    and not is_blocked(state, nr, nc, jr, jc)):
                # Straight jump is legal
                moves.add((jr, jc))
            else:
                # Straight jump blocked → allow diagonal
                for ddr, ddc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    if (ddr, ddc) == (dr, dc) or (ddr, ddc) == (-dr, -dc):
                        continue  # skip same axis
                    diag_r, diag_c = nr + ddr, nc + ddc
                    if (0 <= diag_r < GRID_SIZE and 0 <= diag_c < GRID_SIZE
                            and not is_blocked(state, nr, nc, diag_r, diag_c)):
                        moves.add((diag_r, diag_c))

    return moves


# ------------------------------------------------------------------ #
#  Wall placement                                                     #
# ------------------------------------------------------------------ #

def can_place_wall(state: "GameState", wall: "Wall") -> bool:
    """Return True if *wall* can be legally placed.

    Checks:
    1. Player has walls remaining.
    2. Wall position is within bounds (0..7 for both row and col).
    3. No overlap with existing walls of the same orientation.
    4. No illegal crossing with existing wall of opposite orientation
       at the exact same (row, col).
    5. After placement, both players must still have a path (BFS).
    """
    from quoridor.game import Wall as WallCls  # avoid circular import at module level

    # 1. Walls remaining
    if state.active_player.walls_left <= 0:
        return False

    r, c, o = wall.row, wall.col, wall.orientation

    # 2. Bounds: wall anchor in [0..7]
    if not (0 <= r <= 7 and 0 <= c <= 7):
        return False

    # 3. Overlap with same orientation
    for w in state.walls:
        if w.orientation == o:
            if o == "H":
                # H walls overlap if same row and columns differ by ≤1
                if w.row == r and abs(w.col - c) <= 1:
                    return False
            else:
                # V walls overlap if same col and rows differ by ≤1
                if w.col == c and abs(w.row - r) <= 1:
                    return False

    # 4. Cross with opposite orientation at same anchor point
    for w in state.walls:
        if w.orientation != o and w.row == r and w.col == c:
            return False

    # 5. Path check (temporarily place wall, BFS, then remove)
    state.walls.add(wall)
    ok = all(has_path(state, p) for p in state.players)
    state.walls.discard(wall)

    return ok
