"""
board.py — Core board representation and constants for the Go engine.

This module serves as the 'Source of Truth' for the game state.
It defines the grid, coordinate system, and basic spatial queries
required for the liberty and capture engines.
"""

from __future__ import annotations
from typing import List, Tuple, Dict

# --- Constants ---
# Using integers for performance; these are used as indices in lists/arrays.
EMPTY: int = 0
BLACK: int = 1
WHITE: int = 2

# Type Aliases
Color = int  # 0, 1, or 2
Point = Tuple[int, int]  # (row, col)
Board = List[List[Color]]


def opponent(color: Color) -> Color:
    """
    Returns the opposing color.
    Used frequently in capture logic to check surrounding stones.
    """
    if color == BLACK:
        return WHITE
    if color == WHITE:
        return BLACK
    raise ValueError(f"Invalid color for opponent lookup: {color}")


def create_board(size: int = 19) -> Board:
    """
    Initializes a square grid of 'EMPTY' values.
    Standard Go sizes are 9x9, 13x13, or 19x19.
    """
    return [[EMPTY for _ in range(size)] for _ in range(size)]


def copy_board(board: Board) -> Board:
    """
    Creates a shallow copy of the outer list and deep copies of the inner lists.
    Standard 'copy.deepcopy' is slow; list slicing [:] is the Pythonic
    way to handle 2D grid duplication efficiently for move simulation.
    """
    return [row[:] for row in board]


def board_size(board: Board) -> int:
    """Returns the dimension N of an N x N board."""
    return len(board)


def in_bounds(board: Board, row: int, col: int) -> bool:
    """
    Boundary guard. Always call this before accessing board[row][col]
    to prevent IndexError during neighbor lookups.
    """
    n = board_size(board)
    return 0 <= row < n and 0 <= col < n


def neighbors(board: Board, row: int, col: int) -> List[Point]:
    """
    Finds the 'North, South, East, West' neighbors of a coordinate.
    This is the foundational step for the Breadth-First Search (BFS)
    used in liberty counting.
    """
    # Potential coordinates relative to current position
    candidates = [(row - 1, col), (row + 1, col), (row, col - 1), (row, col + 1)]

    # Filter out coordinates that fall off the edge of the board
    return [(r, c) for r, c in candidates if in_bounds(board, r, c)]


def board_to_string(board: Board) -> str:
    """
    Generates a text-based visualization of the board state.
    Useful for 'Headless' debugging before the Pygame UI is connected.

    Note: Standard Go notation skips 'I' in column labels to avoid
    confusion with '1' or 'J', but we'll stick to A-Z for simplicity.
    """
    symbols: Dict[int, str] = {EMPTY: ".", BLACK: "●", WHITE: "○"}
    n = board_size(board)

    # Header: A B C D ...
    col_labels = "   " + " ".join(chr(ord("A") + c) for c in range(n))
    rows = [col_labels]

    for r in range(n):
        # Row Label (Traditional Go counts from bottom-up, e.g., 19 at the top)
        row_label = str(n - r).rjust(2)
        row_str = " ".join(symbols[board[r][c]] for c in range(n))
        rows.append(f"{row_label} {row_str}")

    return "\n".join(rows)