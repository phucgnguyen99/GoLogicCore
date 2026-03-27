"""
capture.py — Module 1: Liberty & Capture Engine (Graph Theory / BFS)

A "string" in Go is a maximal connected group of stones of the same color.
A string is captured (removed from the board) when it has zero liberties —
i.e., none of its adjacent intersections are empty.

Public API
----------
find_string(board, point)  -> set[Point]
    BFS flood-fill to find all stones connected to *point*.

count_liberties(board, string_points) -> set[Point]
    Return the set of unique empty intersections adjacent to the string.

check_capture(board, last_move) -> tuple[Board, list[set[Point]]]
    Place *last_move* (already on the board), then capture any opponent
    strings with zero liberties.  Returns the updated board and a list of
    captured groups (each group is a set of Points).
"""

from __future__ import annotations
from collections import deque
from typing import Set, List, Tuple

from .board import (
    Board, Color, Point,
    EMPTY, BLACK, WHITE,
    copy_board, board_size, in_bounds, neighbors, opponent,
)


# 1. Flood-fill: find a connected string
def find_string(board: Board, point: Point) -> Set[Point]:
    """
    BFS flood-fill starting at *point*.

    Returns all stones of the same color that are orthogonally connected
    to *point*.  Raises ValueError if *point* is empty.

    Time complexity: O(N²) worst case (entire board is one string).
    Space complexity: O(N²) for the visited set and queue.
    """
    row, col = point
    color: Color = board[row][col]
    if color == EMPTY:
        raise ValueError(f"No stone at {point}.")

    visited: Set[point] = set()
    queue: deque[Point] = deque([point])
    visited.add(point)

    while queue:
        r, c = queue.popleft()
        for nr, nc in neighbors(board, r, c):
            if (nr, nc) not in visited and board[nr][nc] == color:
                visited.add((nr, nc))
                queue.append((nr, nc))

    return visited


# 2. Count liberties of a string
def count_liberties(board: Board, string_points: Set[Point]) -> Set[Point]:
    """
    Return the set of *unique* empty intersections (liberties) adjacent to
    every stone in *string_points*.

    Using a set eliminates double-counting shared liberties.
    """
    liberties: Set[Point] = set()
    for r, c in string_points:
        for nr, nc in neighbors(board, r, c):
            if board[nr][nc] == EMPTY:
                liberties.add((nr, nc))

    return liberties


# ── 3. check_capture: the main capture routine ─────────────────────────────

def check_capture(board: Board, last_move: Point) -> Tuple[Board, List[Set[Point]]]:
    """
    Given a board on which *last_move* has **already been placed**, check for
    and execute captures.

    Algorithm
    ---------
    1. Identify the color of the stone just played.
    2. For every neighbor of *last_move* that belongs to the component, find the opponent's full string via BFS.
    3. If that string has zero liberties -> remove it (capture).
    4. After opponent captures, check whether the placed stone's own string has zero liberties (suicide). Raises IllegalMoveError for it.

    Returns
    _______
    (updated_board, captured_groups)

    """
    row, col = last_move
    placed_color: Color = board[row][col]
    opp: Color = opponent(placed_color)

    result_board: Board = copy_board(board)
    captured_groups: List[Set[Point]] = []
    already_checked: Set[Point] = set()

    for nr, nc in neighbors(result_board, row, col):
        if result_board[nr][nc] != opp or (nr, nc) in already_checked:
            continue

        opp_string = find_string(result_board, (nr, nc))
        already_checked |= opp_string   # avoid re-examining same string

        liberties = count_liberties(result_board, opp_string)
        if len(liberties) == 0:
            # capture: remove the entire group
            for sr, sc in opp_string:
                result_board[sr][sc] = EMPTY
            captured_groups.append(opp_string)

    # --- Suicide check ---
    own_string = find_string(result_board, last_move)
    own_liberties = count_liberties(result_board, own_string)
    if len(own_liberties) == 0:
        raise IllegalMoveError(
            f"Suicide move at {last_move}: the placed stone's group "
            "has zero liberties after captures."
        )

    return result_board, captured_groups



# ── Helper exception ───────────────────────────────────────────────────────

class IllegalMoveError(Exception):
    """Raised when a move violates Go rules."""