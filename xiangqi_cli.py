#!/usr/bin/env python
"""CLI Xiangqi (Chinese Chess) with full rules and medium AI."""

import math
import sys

COLS = 9
ROWS = 10

PIECE_VALUES = {
    "K": 100000,
    "R": 500,
    "N": 300,
    "B": 250,
    "A": 250,
    "C": 350,
    "P": 100,
}


def create_initial_board():
    return [
        ["r", "n", "b", "a", "k", "a", "b", "n", "r"],
        [".", ".", ".", ".", ".", ".", ".", ".", "."],
        [".", "c", ".", ".", ".", ".", ".", "c", "."],
        ["p", ".", "p", ".", "p", ".", "p", ".", "p"],
        [".", ".", ".", ".", ".", ".", ".", ".", "."],
        [".", ".", ".", ".", ".", ".", ".", ".", "."],
        ["P", ".", "P", ".", "P", ".", "P", ".", "P"],
        [".", "C", ".", ".", ".", ".", ".", "C", "."],
        [".", ".", ".", ".", ".", ".", ".", ".", "."],
        ["R", "N", "B", "A", "K", "A", "B", "N", "R"],
    ]


def is_red(piece):
    return "A" <= piece <= "Z"


def side_of(piece):
    if piece == ".":
        return None
    return "red" if is_red(piece) else "black"


def in_bounds(r, c):
    return 0 <= r < ROWS and 0 <= c < COLS


def is_in_palace(r, c, side):
    if side == "red":
        return 7 <= r <= 9 and 3 <= c <= 5
    return 0 <= r <= 2 and 3 <= c <= 5


def crossed_river(r, side):
    return r <= 4 if side == "red" else r >= 5


def apply_move(board, move):
    next_board = [row[:] for row in board]
    piece = next_board[move["from"][0]][move["from"][1]]
    next_board[move["from"][0]][move["from"][1]] = "."
    next_board[move["to"][0]][move["to"][1]] = piece
    return next_board


def find_general(board, side):
    target = "K" if side == "red" else "k"
    for r in range(ROWS):
        for c in range(COLS):
            if board[r][c] == target:
                return r, c
    return None


def clear_path(board, r1, c1, r2, c2):
    if c1 == c2:
        step = 1 if r2 > r1 else -1
        for r in range(r1 + step, r2, step):
            if board[r][c1] != ".":
                return False
        return True
    if r1 == r2:
        step = 1 if c2 > c1 else -1
        for c in range(c1 + step, c2, step):
            if board[r1][c] != ".":
                return False
        return True
    return False


def attacked_by_rook_or_cannon(board, r, c, by_side, is_cannon):
    dirs = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    for dr, dc in dirs:
        nr, nc = r + dr, c + dc
        seen = 0
        while in_bounds(nr, nc):
            piece = board[nr][nc]
            if piece != ".":
                seen += 1
                if not is_cannon:
                    if seen == 1 and side_of(piece) == by_side and piece.upper() == "R":
                        return True
                    break
                if is_cannon and seen == 2 and side_of(piece) == by_side and piece.upper() == "C":
                    return True
                if seen >= 2:
                    break
            nr += dr
            nc += dc
    return False


def is_square_attacked(board, r, c, by_side):
    enemy_general = find_general(board, by_side)
    if enemy_general and enemy_general[1] == c and clear_path(board, enemy_general[0], enemy_general[1], r, c):
        return True

    if attacked_by_rook_or_cannon(board, r, c, by_side, False):
        return True
    if attacked_by_rook_or_cannon(board, r, c, by_side, True):
        return True

    horse_checks = [
        (-2, -1, -1, 0),
        (-2, 1, -1, 0),
        (2, -1, 1, 0),
        (2, 1, 1, 0),
        (-1, -2, 0, -1),
        (1, -2, 0, -1),
        (-1, 2, 0, 1),
        (1, 2, 0, 1),
    ]
    for dr, dc, br, bc in horse_checks:
        nr, nc = r + dr, c + dc
        brp, bcp = r + br, c + bc
        if not in_bounds(nr, nc) or board[brp][bcp] != ".":
            continue
        piece = board[nr][nc]
        if side_of(piece) == by_side and piece.upper() == "N":
            return True

    elephant_checks = [(-2, -2), (-2, 2), (2, -2), (2, 2)]
    for dr, dc in elephant_checks:
        nr, nc = r + dr, c + dc
        brp, bcp = r + dr // 2, c + dc // 2
        if not in_bounds(nr, nc) or board[brp][bcp] != ".":
            continue
        piece = board[nr][nc]
        if side_of(piece) != by_side or piece.upper() != "B":
            continue
        if by_side == "red" and r < 5:
            continue
        if by_side == "black" and r > 4:
            continue
        return True

    advisor_checks = [(-1, -1), (-1, 1), (1, -1), (1, 1)]
    for dr, dc in advisor_checks:
        nr, nc = r + dr, c + dc
        if not in_bounds(nr, nc):
            continue
        piece = board[nr][nc]
        if side_of(piece) != by_side or piece.upper() != "A":
            continue
        if not is_in_palace(nr, nc, by_side):
            continue
        return True

    general_checks = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    for dr, dc in general_checks:
        nr, nc = r + dr, c + dc
        if not in_bounds(nr, nc):
            continue
        piece = board[nr][nc]
        if side_of(piece) != by_side or piece.upper() != "K":
            continue
        if not is_in_palace(nr, nc, by_side):
            continue
        return True

    if by_side == "red":
        if in_bounds(r + 1, c) and board[r + 1][c] == "P":
            return True
        if in_bounds(r, c - 1) and board[r][c - 1] == "P" and crossed_river(r, "red"):
            return True
        if in_bounds(r, c + 1) and board[r][c + 1] == "P" and crossed_river(r, "red"):
            return True
    else:
        if in_bounds(r - 1, c) and board[r - 1][c] == "p":
            return True
        if in_bounds(r, c - 1) and board[r][c - 1] == "p" and crossed_river(r, "black"):
            return True
        if in_bounds(r, c + 1) and board[r][c + 1] == "p" and crossed_river(r, "black"):
            return True

    return False


def is_in_check(board, side):
    general = find_general(board, side)
    if not general:
        return True
    return is_square_attacked(board, general[0], general[1], "black" if side == "red" else "red")


def can_land(board, r, c, side):
    target = board[r][c]
    return target == "." or side_of(target) != side


def add_straight_moves(board, r, c, side, moves, is_cannon):
    dirs = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    for dr, dc in dirs:
        nr, nc = r + dr, c + dc
        jumped = False
        while in_bounds(nr, nc):
            target = board[nr][nc]
            if not is_cannon:
                if target == ".":
                    moves.append((nr, nc))
                else:
                    if side_of(target) != side:
                        moves.append((nr, nc))
                    break
            else:
                if not jumped:
                    if target == ".":
                        moves.append((nr, nc))
                    else:
                        jumped = True
                else:
                    if target != ".":
                        if side_of(target) != side:
                            moves.append((nr, nc))
                        break
            nr += dr
            nc += dc


def get_pseudo_moves(board, r, c, piece):
    moves = []
    side = side_of(piece)
    piece_type = piece.upper()

    if piece_type == "R":
        add_straight_moves(board, r, c, side, moves, False)
    elif piece_type == "C":
        add_straight_moves(board, r, c, side, moves, True)
    elif piece_type == "N":
        jumps = [
            (-2, -1, -1, 0),
            (-2, 1, -1, 0),
            (2, -1, 1, 0),
            (2, 1, 1, 0),
            (-1, -2, 0, -1),
            (1, -2, 0, -1),
            (-1, 2, 0, 1),
            (1, 2, 0, 1),
        ]
        for dr, dc, br, bc in jumps:
            nr, nc = r + dr, c + dc
            brp, bcp = r + br, c + bc
            if not in_bounds(nr, nc) or board[brp][bcp] != ".":
                continue
            if can_land(board, nr, nc, side):
                moves.append((nr, nc))
    elif piece_type == "B":
        steps = [(-2, -2), (-2, 2), (2, -2), (2, 2)]
        for dr, dc in steps:
            nr, nc = r + dr, c + dc
            brp, bcp = r + dr // 2, c + dc // 2
            if not in_bounds(nr, nc) or board[brp][bcp] != ".":
                continue
            if side == "red" and nr < 5:
                continue
            if side == "black" and nr > 4:
                continue
            if can_land(board, nr, nc, side):
                moves.append((nr, nc))
    elif piece_type == "A":
        steps = [(-1, -1), (-1, 1), (1, -1), (1, 1)]
        for dr, dc in steps:
            nr, nc = r + dr, c + dc
            if not in_bounds(nr, nc):
                continue
            if not is_in_palace(nr, nc, side):
                continue
            if can_land(board, nr, nc, side):
                moves.append((nr, nc))
    elif piece_type == "K":
        steps = [(-1, 0), (1, 0), (0, -1), (0, 1)]
        for dr, dc in steps:
            nr, nc = r + dr, c + dc
            if not in_bounds(nr, nc):
                continue
            if not is_in_palace(nr, nc, side):
                continue
            if can_land(board, nr, nc, side):
                moves.append((nr, nc))
        other = find_general(board, "black" if side == "red" else "red")
        if other and other[1] == c and clear_path(board, r, c, other[0], other[1]):
            moves.append(other)
    elif piece_type == "P":
        forward = -1 if side == "red" else 1
        nr = r + forward
        if in_bounds(nr, c) and can_land(board, nr, c, side):
            moves.append((nr, c))
        if crossed_river(r, side):
            for dc in (-1, 1):
                nc = c + dc
                if in_bounds(r, nc) and can_land(board, r, nc, side):
                    moves.append((r, nc))

    return moves


def get_legal_moves(board, side):
    moves = []
    for r in range(ROWS):
        for c in range(COLS):
            piece = board[r][c]
            if piece == "." or side_of(piece) != side:
                continue
            pseudo = get_pseudo_moves(board, r, c, piece)
            for dest in pseudo:
                next_board = apply_move(board, {"from": (r, c), "to": dest})
                if not is_in_check(next_board, side):
                    moves.append({"from": (r, c), "to": dest})
    return moves


def evaluate_board(board):
    score = 0
    for r in range(ROWS):
        for c in range(COLS):
            piece = board[r][c]
            if piece == ".":
                continue
            base = PIECE_VALUES.get(piece.upper(), 0)
            bonus = 0
            if piece.upper() == "P":
                if side_of(piece) == "red":
                    bonus = (9 - r) * 4
                else:
                    bonus = r * 4
            value = base + bonus
            score += value if side_of(piece) == "black" else -value
    return score


def minimax(board, depth, alpha, beta, side):
    moves = get_legal_moves(board, side)
    if depth == 0 or not moves:
        if not moves:
            if is_in_check(board, side):
                return -100000 if side == "black" else 100000
            return -80000 if side == "black" else 80000
        return evaluate_board(board)

    if side == "black":
        max_eval = -math.inf
        for move in moves:
            next_board = apply_move(board, move)
            eval_score = minimax(next_board, depth - 1, alpha, beta, "red")
            max_eval = max(max_eval, eval_score)
            alpha = max(alpha, eval_score)
            if beta <= alpha:
                break
        return max_eval

    min_eval = math.inf
    for move in moves:
        next_board = apply_move(board, move)
        eval_score = minimax(next_board, depth - 1, alpha, beta, "black")
        min_eval = min(min_eval, eval_score)
        beta = min(beta, eval_score)
        if beta <= alpha:
            break
    return min_eval


def find_best_move(board, side, depth):
    moves = get_legal_moves(board, side)
    if not moves:
        return None
    best_move = None
    best_score = -math.inf if side == "black" else math.inf
    for move in moves:
        next_board = apply_move(board, move)
        score = minimax(next_board, depth - 1, -math.inf, math.inf, "red" if side == "black" else "black")
        if side == "black":
            if score > best_score:
                best_score = score
                best_move = move
        else:
            if score < best_score:
                best_score = score
                best_move = move
    return best_move


def print_board(board):
    header = "    " + " ".join("abcdefghi")
    print(header)
    for r in range(ROWS):
        row = " ".join(board[r])
        print(f" {r}  {row}  {r}")
    print(header)


def parse_move(text):
    cleaned = text.replace("->", " ").replace(",", " ").strip().lower()
    parts = cleaned.split()
    if len(parts) == 1 and len(parts[0]) == 4:
        parts = [parts[0][:2], parts[0][2:]]
    if len(parts) != 2:
        return None
    return parse_coord(parts[0]), parse_coord(parts[1])


def parse_coord(token):
    if len(token) != 2:
        return None
    col = token[0]
    row = token[1]
    if col < "a" or col > "i" or row < "0" or row > "9":
        return None
    return int(row), ord(col) - ord("a")


def move_to_str(move):
    fr, fc = move["from"]
    tr, tc = move["to"]
    return f"{chr(fc + ord('a'))}{fr}{chr(tc + ord('a'))}{tr}"


def choose_side():
    while True:
        choice = input("Play as red or black? (r/b): ").strip().lower()
        if choice in ("r", "red"):
            return "red"
        if choice in ("b", "black"):
            return "black"
        print("Please enter r or b.")


def main():
    print("Xiangqi CLI - full rules, medium AI")
    print("Input format: a0a1 or a0 a1 (rows 0-9, cols a-i). Red is bottom.")
    print("Commands: help, new, quit")

    board = create_initial_board()
    human_side = choose_side()
    ai_side = "black" if human_side == "red" else "red"
    current_side = "red"

    while True:
        print()
        print_board(board)

        if not get_legal_moves(board, current_side):
            if is_in_check(board, current_side):
                winner = "Black" if current_side == "red" else "Red"
                print(f"Checkmate. {winner} wins.")
            else:
                print("Stalemate. Draw.")
            cmd = input("Type 'new' to restart or 'quit' to exit: ").strip().lower()
            if cmd == "new":
                board = create_initial_board()
                current_side = "red"
                continue
            return

        if current_side == human_side:
            if is_in_check(board, current_side):
                print("Check!")
            cmd = input(f"{current_side} to move: ").strip().lower()
            if cmd in ("quit", "exit"):
                return
            if cmd == "help":
                print("Enter moves like a0a1 or a0 a1. 'new' restarts.")
                continue
            if cmd == "new":
                board = create_initial_board()
                current_side = "red"
                continue
            parsed = parse_move(cmd)
            if not parsed or not parsed[0] or not parsed[1]:
                print("Invalid move format.")
                continue
            src, dst = parsed
            piece = board[src[0]][src[1]]
            if piece == "." or side_of(piece) != current_side:
                print("No valid piece selected.")
                continue
            legal = [m for m in get_legal_moves(board, current_side) if m["from"] == src and m["to"] == dst]
            if not legal:
                print("Illegal move.")
                continue
            board = apply_move(board, legal[0])
            current_side = ai_side
        else:
            print("AI thinking...")
            move = find_best_move(board, current_side, 3)
            if not move:
                continue
            board = apply_move(board, move)
            print(f"AI plays {move_to_str(move)}")
            current_side = human_side


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nBye.")
        sys.exit(0)
