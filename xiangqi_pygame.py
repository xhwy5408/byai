#!/usr/bin/env python
"""Pygame Xiangqi (Chinese Chess) with full rules and medium AI."""

import math
import sys

import pygame

COLS = 9
ROWS = 10
CELL = 60
MARGIN = 30
ORIGIN_X = 30
ORIGIN_Y = 30
BOARD_W = MARGIN * 2 + CELL * (COLS - 1)
BOARD_H = MARGIN * 2 + CELL * (ROWS - 1)
PANEL_W = 260
WIN_W = BOARD_W + PANEL_W + 40
WIN_H = BOARD_H + 40

AI_SIDE = "black"

PIECE_VALUES = {
    "K": 100000,
    "R": 500,
    "N": 300,
    "B": 250,
    "A": 250,
    "C": 350,
    "P": 100,
}

LABELS = {
    "red": {
        "K": "帅",
        "A": "仕",
        "B": "相",
        "N": "马",
        "R": "车",
        "C": "炮",
        "P": "兵",
    },
    "black": {
        "K": "将",
        "A": "士",
        "B": "象",
        "N": "马",
        "R": "车",
        "C": "炮",
        "P": "卒",
    },
}

COLORS = {
    "wood_light": (231, 199, 154),
    "wood_mid": (201, 154, 96),
    "paper": (246, 239, 227),
    "ink": (42, 29, 17),
    "red": (192, 58, 43),
    "black": (31, 28, 26),
    "hint": (58, 107, 89),
    "accent": (209, 143, 43),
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


def to_screen(r, c):
    return ORIGIN_X + c * CELL, ORIGIN_Y + r * CELL


def from_screen(x, y):
    r = round((y - ORIGIN_Y) / CELL)
    c = round((x - ORIGIN_X) / CELL)
    if not in_bounds(r, c):
        return None
    return r, c


def draw_board(screen, font):
    screen.fill(COLORS["wood_light"])
    board_rect = pygame.Rect(20, 20, BOARD_W, BOARD_H)
    pygame.draw.rect(screen, COLORS["wood_mid"], board_rect, border_radius=12)
    inner = pygame.Rect(ORIGIN_X, ORIGIN_Y, BOARD_W - 20, BOARD_H - 20)
    pygame.draw.rect(screen, COLORS["paper"], inner, border_radius=8)

    start_x = ORIGIN_X
    start_y = ORIGIN_Y
    for r in range(ROWS):
        y = start_y + r * CELL
        pygame.draw.line(screen, COLORS["ink"], (start_x, y), (start_x + CELL * (COLS - 1), y), 2)
    for c in range(COLS):
        x = start_x + c * CELL
        if c == 0 or c == COLS - 1:
            pygame.draw.line(screen, COLORS["ink"], (x, start_y), (x, start_y + CELL * (ROWS - 1)), 2)
        else:
            pygame.draw.line(screen, COLORS["ink"], (x, start_y), (x, start_y + CELL * 4), 2)
            pygame.draw.line(screen, COLORS["ink"], (x, start_y + CELL * 5), (x, start_y + CELL * 9), 2)

    draw_line(screen, 3, 0, 5, 2)
    draw_line(screen, 5, 0, 3, 2)
    draw_line(screen, 3, 7, 5, 9)
    draw_line(screen, 5, 7, 3, 9)

    river_font = pygame.font.SysFont("Palatino Linotype", 16)
    text1 = river_font.render("CHU HE", True, COLORS["wood_mid"])
    text2 = river_font.render("HAN JIE", True, COLORS["wood_mid"])
    screen.blit(text1, (start_x + CELL * 1.2, start_y + CELL * 4.25))
    screen.blit(text2, (start_x + CELL * 5.4, start_y + CELL * 4.25))


def draw_line(screen, c1, r1, c2, r2):
    start_x = ORIGIN_X + c1 * CELL
    start_y = ORIGIN_Y + r1 * CELL
    end_x = ORIGIN_X + c2 * CELL
    end_y = ORIGIN_Y + r2 * CELL
    pygame.draw.line(screen, COLORS["ink"], (start_x, start_y), (end_x, end_y), 2)


def draw_pieces(screen, font, board, selected, legal_moves):
    for r in range(ROWS):
        for c in range(COLS):
            piece = board[r][c]
            if piece == ".":
                continue
            x, y = to_screen(r, c)
            is_red_piece = is_red(piece)
            fill = (251, 233, 229) if is_red_piece else (230, 224, 220)
            edge = COLORS["red"] if is_red_piece else COLORS["black"]
            pygame.draw.circle(screen, fill, (x, y), 22)
            pygame.draw.circle(screen, edge, (x, y), 22, 2)
            label = LABELS["red" if is_red_piece else "black"][piece.upper()]
            text = font.render(label, True, edge)
            text_rect = text.get_rect(center=(x, y))
            screen.blit(text, text_rect)

            if selected == (r, c):
                pygame.draw.circle(screen, COLORS["accent"], (x, y), 26, 3)

    for move in legal_moves:
        x, y = to_screen(move[0], move[1])
        pygame.draw.circle(screen, COLORS["hint"], (x, y), 6)


def draw_panel(screen, small_font, status_text):
    x = BOARD_W + 40
    panel_rect = pygame.Rect(x, 20, PANEL_W, BOARD_H)
    pygame.draw.rect(screen, (246, 239, 227), panel_rect, border_radius=10)
    pygame.draw.rect(screen, (90, 70, 50), panel_rect, 1, border_radius=10)

    status = small_font.render(status_text, True, COLORS["hint"])
    screen.blit(status, (x + 16, 40))

    lines = [
        "Red: 帅 仕 相 马 车 炮 兵",
        "Black: 将 士 象 马 车 炮 卒",
        "Click a piece to see moves.",
        "Red moves first.",
    ]
    for i, line in enumerate(lines):
        text = small_font.render(line, True, COLORS["ink"])
        screen.blit(text, (x + 16, 80 + i * 22))


def update_status(board, side, game_over):
    if game_over:
        return "Game over"
    if is_in_check(board, side):
        return f"{side.capitalize()} to move - Check!"
    return f"{side.capitalize()} to move"


def evaluate_turn_state(board, side):
    legal = get_legal_moves(board, side)
    if not legal:
        if is_in_check(board, side):
            winner = "Black" if side == "red" else "Red"
            return True, f"{winner} wins by checkmate."
        return True, "Stalemate."
    if is_in_check(board, side):
        return False, f"{side.capitalize()} to move - Check!"
    return False, f"{side.capitalize()} to move"


def pick_font(names, size):
    for name in names:
        path = pygame.font.match_font(name)
        if path:
            return pygame.font.Font(path, size)
    return pygame.font.SysFont(None, size)


def render(screen, board, piece_font, ui_font, selected, legal_moves, status_text):
    draw_board(screen, piece_font)
    draw_pieces(screen, piece_font, board, selected, legal_moves)
    draw_panel(screen, ui_font, status_text)
    pygame.display.flip()


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIN_W, WIN_H))
    pygame.display.set_caption("Xiangqi - Pygame")
    piece_font = pick_font(["SimSun", "SimHei", "Microsoft YaHei"], 20)
    ui_font = pick_font(["Microsoft YaHei", "SimSun", "SimHei"], 16)

    board = create_initial_board()
    current_side = "red"
    selected = None
    legal_moves = []
    ai_thinking = False
    game_over = False
    game_over, status_text = evaluate_turn_state(board, current_side)

    clock = pygame.time.Clock()

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit(0)
            if event.type == pygame.MOUSEBUTTONDOWN and not ai_thinking and not game_over:
                pos = from_screen(*event.pos)
                if not pos:
                    continue
                r, c = pos
                piece = board[r][c]
                side = side_of(piece)

                if selected and (r, c) in legal_moves:
                    board = apply_move(board, {"from": selected, "to": (r, c)})
                    selected = None
                    legal_moves = []
                    current_side = "black" if current_side == "red" else "red"
                    game_over, status_text = evaluate_turn_state(board, current_side)
                elif piece != "." and side == current_side:
                    selected = (r, c)
                    legal_moves = [m["to"] for m in get_legal_moves(board, current_side) if m["from"] == selected]
                else:
                    selected = None
                    legal_moves = []

        if not game_over and current_side == AI_SIDE and not ai_thinking:
            ai_thinking = True
            status_text = "AI thinking..."
            render(screen, board, piece_font, ui_font, selected, legal_moves, status_text)
            pygame.event.pump()
            move = find_best_move(board, AI_SIDE, 3)
            if move:
                board = apply_move(board, move)
            current_side = "red"
            ai_thinking = False
            game_over, status_text = evaluate_turn_state(board, current_side)

        render(screen, board, piece_font, ui_font, selected, legal_moves, status_text)
        clock.tick(30)


if __name__ == "__main__":
    main()
