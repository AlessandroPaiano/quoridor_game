"""
ai.py – AI opponent for Quoridor with 3 difficulty levels.

Level 1 (Easy):   Greedy advance + random walls.
Level 2 (Medium): Smart path-based play with aggressive wall placement.
Level 3 (Hard):   Full evaluation of moves and walls, looks ahead,
                   always picks the optimal action.
"""

import random
from collections import deque
from typing import List, Tuple, Optional, TYPE_CHECKING

from quoridor.constants import GRID_SIZE
from quoridor.game import Wall
from quoridor.rules import legal_pawn_moves, can_place_wall
from quoridor.pathfinding import has_path, is_blocked

if TYPE_CHECKING:
    from quoridor.game import GameState, Player


# ------------------------------------------------------------------ #
#  Shortest-path helper (BFS distance to goal row)                    #
# ------------------------------------------------------------------ #

def _shortest_path_length(state: "GameState", player: "Player") -> int:
    """BFS distance from player's position to any cell in goal row.
    Returns 999 if no path."""
    start = (player.row, player.col)
    goal_row = player.goal_row
    if player.row == goal_row:
        return 0
    visited = {start}
    queue = deque([(start, 0)])
    while queue:
        (r, c), dist = queue.popleft()
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < GRID_SIZE and 0 <= nc < GRID_SIZE:
                if (nr, nc) not in visited and not is_blocked(state, r, c, nr, nc):
                    if nr == goal_row:
                        return dist + 1
                    visited.add((nr, nc))
                    queue.append(((nr, nc), dist + 1))
    return 999


def _all_legal_walls(state: "GameState") -> List[Wall]:
    """Generate all legal wall placements for the active player."""
    walls = []
    if state.active_player.walls_left <= 0:
        return walls
    for r in range(8):
        for c in range(8):
            for o in ("H", "V"):
                w = Wall(r, c, o)
                if can_place_wall(state, w):
                    walls.append(w)
    return walls


def _best_pawn_move(state: "GameState") -> Tuple[Tuple[int, int], int]:
    """Return (best_move, best_distance) — the pawn move that minimises
    the AI's shortest path to its goal row."""
    ai_idx = state.current_player
    moves = legal_pawn_moves(state, ai_idx)
    best_move = None
    best_dist = 999
    for (r, c) in moves:
        old_r, old_c = state.players[ai_idx].row, state.players[ai_idx].col
        state.players[ai_idx].row, state.players[ai_idx].col = r, c
        d = _shortest_path_length(state, state.players[ai_idx])
        state.players[ai_idx].row, state.players[ai_idx].col = old_r, old_c
        if d < best_dist:
            best_dist = d
            best_move = (r, c)
    return best_move, best_dist


def _score_wall(state: "GameState", w: Wall, ai_idx: int) -> float:
    """Score a wall placement: how much it hurts the opponent minus
    how much it hurts the AI. Higher is better."""
    opp_idx = 1 - ai_idx
    opp_dist_before = _shortest_path_length(state, state.players[opp_idx])
    ai_dist_before = _shortest_path_length(state, state.players[ai_idx])

    state.walls.add(w)
    opp_dist_after = _shortest_path_length(state, state.players[opp_idx])
    ai_dist_after = _shortest_path_length(state, state.players[ai_idx])
    state.walls.discard(w)

    opp_gain = opp_dist_after - opp_dist_before   # positive = good for AI
    ai_cost = ai_dist_after - ai_dist_before       # positive = bad for AI
    return opp_gain - ai_cost * 0.5


def _best_wall(state: "GameState", max_candidates: int = 999) -> Tuple[Optional[Wall], float]:
    """Find the wall that maximises the score. Returns (wall, score).
    If max_candidates < total, randomly sample."""
    ai_idx = state.current_player
    walls = _all_legal_walls(state)
    if not walls:
        return None, -999.0

    if len(walls) > max_candidates:
        random.shuffle(walls)
        walls = walls[:max_candidates]

    best_w = None
    best_score = -999.0
    for w in walls:
        s = _score_wall(state, w, ai_idx)
        if s > best_score:
            best_score = s
            best_w = w
    return best_w, best_score


# ------------------------------------------------------------------ #
#  Level 1 – Easy                                                     #
# ------------------------------------------------------------------ #

def _ai_easy(state: "GameState") -> Tuple[str, object]:
    """Greedy advance. Places walls occasionally when they really help."""
    ai_idx = state.current_player
    opp_idx = 1 - ai_idx
    best_move, ai_dist = _best_pawn_move(state)

    # Check if we're winning on distance → just advance
    opp_dist = _shortest_path_length(state, state.players[opp_idx])

    # Place wall 40% of the time if we have walls
    if state.active_player.walls_left > 0 and random.random() < 0.40:
        wall, score = _best_wall(state, max_candidates=30)
        if wall is not None and score >= 1.0:
            return ("wall", wall)

    # If opponent is closer, try harder to place a wall
    if opp_dist <= ai_dist and state.active_player.walls_left > 0:
        wall, score = _best_wall(state, max_candidates=20)
        if wall is not None and score >= 0.5:
            return ("wall", wall)

    return ("move", best_move)


# ------------------------------------------------------------------ #
#  Level 2 – Medium                                                   #
# ------------------------------------------------------------------ #

def _ai_medium(state: "GameState") -> Tuple[str, object]:
    """Smart play: always evaluates both advancing and wall placement,
    picks whichever yields the best board state."""
    ai_idx = state.current_player
    opp_idx = 1 - ai_idx

    best_move, ai_dist_after_move = _best_pawn_move(state)
    opp_dist = _shortest_path_length(state, state.players[opp_idx])

    # If we can win this turn, just go
    if ai_dist_after_move == 0:
        return ("move", best_move)

    # Evaluate best wall
    wall_action = None
    if state.active_player.walls_left > 0:
        wall, wall_score = _best_wall(state, max_candidates=60)
        if wall is not None:
            # Compare: is placing this wall better than advancing?
            # Advancing reduces our distance by ~1 typically
            advance_value = 1.0
            if wall_score > advance_value:
                wall_action = wall

            # If opponent is ahead or close, prioritise walls more
            if opp_dist <= ai_dist_after_move + 1 and wall_score >= 0.5:
                wall_action = wall

    if wall_action is not None:
        return ("wall", wall_action)

    return ("move", best_move)


# ------------------------------------------------------------------ #
#  Level 3 – Hard                                                     #
# ------------------------------------------------------------------ #

def _evaluate_full(state: "GameState", ai_idx: int) -> float:
    """Full board evaluation. Higher = better for AI."""
    opp_idx = 1 - ai_idx
    ai_dist = _shortest_path_length(state, state.players[ai_idx])
    opp_dist = _shortest_path_length(state, state.players[opp_idx])
    wall_adv = (state.players[ai_idx].walls_left -
                state.players[opp_idx].walls_left) * 0.15
    return (opp_dist - ai_dist) + wall_adv


def _ai_hard(state: "GameState") -> Tuple[str, object]:
    """Strong AI: evaluates every pawn move and the best wall candidates.
    Uses cheap pre-scoring to find promising walls, then runs 1-ply
    opponent-reply lookahead only on the top candidates."""
    ai_idx = state.current_player
    opp_idx = 1 - ai_idx
    moves = legal_pawn_moves(state, ai_idx)

    best_action = None
    best_score = -9999.0

    # --- Evaluate pawn moves with opponent reply ---
    for (r, c) in moves:
        old_r, old_c = state.players[ai_idx].row, state.players[ai_idx].col
        state.players[ai_idx].row, state.players[ai_idx].col = r, c

        # Instant win
        if r == state.players[ai_idx].goal_row:
            state.players[ai_idx].row, state.players[ai_idx].col = old_r, old_c
            return ("move", (r, c))

        score = _evaluate_with_opponent_reply(state, ai_idx, opp_idx)
        state.players[ai_idx].row, state.players[ai_idx].col = old_r, old_c

        if score > best_score:
            best_score = score
            best_action = ("move", (r, c))

    # --- Pre-score ALL walls cheaply, then deep-evaluate top 15 ---
    if state.active_player.walls_left > 0:
        walls = _all_legal_walls(state)
        # Cheap pre-scoring pass
        scored = []
        for w in walls:
            s = _score_wall(state, w, ai_idx)
            scored.append((s, w))
        # Sort descending and take top candidates
        scored.sort(key=lambda x: x[0], reverse=True)
        top_walls = [w for (_, w) in scored[:15]]

        # Deep evaluation with opponent reply on top walls only
        for w in top_walls:
            state.walls.add(w)
            old_wl = state.active_player.walls_left
            state.active_player.walls_left -= 1

            score = _evaluate_with_opponent_reply(state, ai_idx, opp_idx)

            state.active_player.walls_left = old_wl
            state.walls.discard(w)

            if score > best_score:
                best_score = score
                best_action = ("wall", w)

    return best_action


def _evaluate_with_opponent_reply(state: "GameState",
                                  ai_idx: int, opp_idx: int) -> float:
    """Simulate opponent's best pawn move, then evaluate.
    This gives 1-ply lookahead."""
    # Opponent's best move (greedy shortest path)
    opp_moves = legal_pawn_moves(state, opp_idx)
    if not opp_moves:
        return _evaluate_full(state, ai_idx)

    worst_for_ai = 9999.0
    for (r, c) in opp_moves:
        old_r, old_c = state.players[opp_idx].row, state.players[opp_idx].col
        state.players[opp_idx].row, state.players[opp_idx].col = r, c
        ev = _evaluate_full(state, ai_idx)
        state.players[opp_idx].row, state.players[opp_idx].col = old_r, old_c
        if ev < worst_for_ai:
            worst_for_ai = ev

    return worst_for_ai


# ------------------------------------------------------------------ #
#  Public API                                                         #
# ------------------------------------------------------------------ #

def ai_choose_action(state: "GameState") -> Tuple[str, object]:
    """Choose an action for the AI based on the current difficulty level.

    Returns:
        ("move", (row, col))  or  ("wall", Wall)
    """
    level = state.ai_level
    if level == 1:
        return _ai_easy(state)
    elif level == 2:
        return _ai_medium(state)
    else:
        return _ai_hard(state)
