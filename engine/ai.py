"""AI 引擎：Minimax + Alpha-Beta 剪枝搜索"""

import random
from .constants import RED, BLACK
from .move_generator import get_all_legal_moves, is_in_check
from .evaluator import evaluate


# 搜索深度配置
DEPTH_EASY = 1
DEPTH_MEDIUM = 3

# 最大/最小分数
INF = 1000000


def get_best_move(board, color, difficulty='medium'):
    """获取 AI 的最佳走法

    Args:
        board: 当前棋盘状态
        color: AI 的棋子颜色 (RED 或 BLACK)
        difficulty: 'easy' 或 'medium'

    Returns:
        (from_row, from_col, to_row, to_col) 或 None（无合法走法时）
    """
    depth = DEPTH_MEDIUM if difficulty == 'medium' else DEPTH_EASY

    moves = get_all_legal_moves(board, color)
    if not moves:
        return None

    # 走法排序：先搜有吃子的走法，提高剪枝效率
    moves = _order_moves(board, moves)

    best_move = None
    if color == RED:
        best_score = -INF
        for from_row, from_col, to_row, to_col in moves:
            board.make_move(from_row, from_col, to_row, to_col)
            score = _minimax(board, depth - 1, -INF, INF, False)
            board.undo_move()
            if score > best_score:
                best_score = score
                best_move = (from_row, from_col, to_row, to_col)
    else:
        best_score = INF
        for from_row, from_col, to_row, to_col in moves:
            board.make_move(from_row, from_col, to_row, to_col)
            score = _minimax(board, depth - 1, -INF, INF, True)
            board.undo_move()
            if score < best_score:
                best_score = score
                best_move = (from_row, from_col, to_row, to_col)

    return best_move


def _order_moves(board, moves):
    """走法排序：吃大子优先、用小子吃大子优先（MVV-LVA）"""
    def move_score(move):
        from_row, from_col, to_row, to_col = move
        target = board.get_piece(to_row, to_col)
        attacker = board.get_piece(from_row, from_col)
        if target != 0:
            # 用小子吃大子分数更高（负得越多越优先排序）
            return -(abs(target) * 10 - abs(attacker))
        return 0

    random.shuffle(moves)
    moves.sort(key=move_score)
    return moves


def _minimax(board, depth, alpha, beta, maximizing):
    """Minimax + Alpha-Beta 剪枝

    Args:
        board: 当前棋盘
        depth: 剩余搜索深度
        alpha, beta: 剪枝边界
        maximizing: True 表示红方（最大化分数），False 表示黑方（最小化分数）

    Returns:
        局面评价值
    """
    current_color = RED if maximizing else BLACK

    if depth == 0:
        return evaluate(board)

    legal_moves = get_all_legal_moves(board, current_color)

    if not legal_moves:
        # 当前方无棋可走（被将死或困毙）：对当前方极差
        return -INF + (10 - depth) if maximizing else INF - (10 - depth)

    # 在搜索树内部也做走法排序（浅排序：只按是否有吃子）
    legal_moves.sort(key=lambda m: 0 if board.get_piece(m[2], m[3]) == 0 else -1)

    if maximizing:
        max_eval = -INF
        for from_row, from_col, to_row, to_col in legal_moves:
            board.make_move(from_row, from_col, to_row, to_col)
            eval_score = _minimax(board, depth - 1, alpha, beta, False)
            board.undo_move()
            if eval_score > max_eval:
                max_eval = eval_score
            if max_eval > alpha:
                alpha = max_eval
            if beta <= alpha:
                break
        return max_eval
    else:
        min_eval = INF
        for from_row, from_col, to_row, to_col in legal_moves:
            board.make_move(from_row, from_col, to_row, to_col)
            eval_score = _minimax(board, depth - 1, alpha, beta, True)
            board.undo_move()
            if eval_score < min_eval:
                min_eval = eval_score
            if min_eval < beta:
                beta = min_eval
            if beta <= alpha:
                break
        return min_eval
