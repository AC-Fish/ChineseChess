"""棋子走法规则

每种棋子实现 get_xxx_moves(board, row, col) 返回潜在目标位置列表。
注意：这里的走法不检查走后是否导致己方被将（由 move_generator 负责）。
"""

from .constants import ROWS, COLS, RED, BLACK, KING, ADVISOR, ELEPHANT, HORSE, ROOK, CANNON, PAWN


def get_raw_moves(board, row, col):
    """根据棋子类型分发到对应的走法函数"""
    piece = board.get_piece(row, col)
    piece_type = abs(piece)
    color = board.get_piece_color(piece)

    if piece_type == KING:
        return _get_king_moves(board, row, col, color)
    elif piece_type == ADVISOR:
        return _get_advisor_moves(board, row, col, color)
    elif piece_type == ELEPHANT:
        return _get_elephant_moves(board, row, col, color)
    elif piece_type == HORSE:
        return _get_horse_moves(board, row, col, color)
    elif piece_type == ROOK:
        return _get_rook_moves(board, row, col, color)
    elif piece_type == CANNON:
        return _get_cannon_moves(board, row, col, color)
    elif piece_type == PAWN:
        return _get_pawn_moves(board, row, col, color)
    return []


def _get_king_moves(board, row, col, color):
    """将/帅：九宫格内横竖各一步"""
    moves = []
    directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    for dr, dc in directions:
        nr, nc = row + dr, col + dc
        if not board.in_bounds(nr, nc):
            continue
        if not board.is_in_palace(nr, nc, color):
            continue
        target = board.get_piece(nr, nc)
        if target == 0 or board.get_piece_color(target) != color:
            moves.append((nr, nc))
    return moves


def _get_advisor_moves(board, row, col, color):
    """仕/士：九宫格内斜走一步"""
    moves = []
    directions = [(-1, -1), (-1, 1), (1, -1), (1, 1)]
    for dr, dc in directions:
        nr, nc = row + dr, col + dc
        if not board.in_bounds(nr, nc):
            continue
        if not board.is_in_palace(nr, nc, color):
            continue
        target = board.get_piece(nr, nc)
        if target == 0 or board.get_piece_color(target) != color:
            moves.append((nr, nc))
    return moves


def _get_elephant_moves(board, row, col, color):
    """相/象：田字对角走（斜走两格），注意塞象眼，不能过河"""
    moves = []
    # 四个对角方向，每个方向有对应的"象眼"位置
    directions = [
        (-2, -2, -1, -1),  # 左上: 目标(2,2), 象眼(1,1)
        (-2, 2, -1, 1),    # 右上
        (2, -2, 1, -1),    # 左下
        (2, 2, 1, 1),      # 右下
    ]
    for dr, dc, er, ec in directions:
        nr, nc = row + dr, col + dc
        eye_r, eye_c = row + er, col + ec
        if not board.in_bounds(nr, nc):
            continue
        # 不能过河
        if board.has_crossed_river(nr, color):
            continue
        # 检查象眼是否被堵
        if board.get_piece(eye_r, eye_c) != 0:
            continue
        target = board.get_piece(nr, nc)
        if target == 0 or board.get_piece_color(target) != color:
            moves.append((nr, nc))
    return moves


def _get_horse_moves(board, row, col, color):
    """马：日字形走法，注意蹩马脚"""
    moves = []
    # 马走日字：先直走一步（马脚），再斜走一步（目标）
    # 格式: (dr, dc, leg_r_offset, leg_c_offset)
    # 其中 (leg_r, leg_c) = (row + leg_r_offset, col + leg_c_offset) 是马脚位置
    directions = [
        (-2, -1, -1, 0),   # 上左: 目标上2左1, 马脚上1
        (-2, 1, -1, 0),    # 上右
        (2, -1, 1, 0),     # 下左
        (2, 1, 1, 0),      # 下右
        (-1, -2, 0, -1),   # 左上: 目标上1左2, 马脚左1
        (-1, 2, 0, 1),     # 右上
        (1, -2, 0, -1),    # 左下
        (1, 2, 0, 1),      # 右下
    ]
    for dr, dc, leg_r_off, leg_c_off in directions:
        nr, nc = row + dr, col + dc
        leg_r, leg_c = row + leg_r_off, col + leg_c_off
        if not board.in_bounds(nr, nc):
            continue
        # 检查马脚是否被蹩
        if board.get_piece(leg_r, leg_c) != 0:
            continue
        target = board.get_piece(nr, nc)
        if target == 0 or board.get_piece_color(target) != color:
            moves.append((nr, nc))
    return moves


def _get_rook_moves(board, row, col, color):
    """车：横竖任意格（直线滑动）"""
    moves = []
    directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    for dr, dc in directions:
        nr, nc = row + dr, col + dc
        while board.in_bounds(nr, nc):
            target = board.get_piece(nr, nc)
            if target == 0:
                moves.append((nr, nc))
            else:
                if board.get_piece_color(target) != color:
                    moves.append((nr, nc))  # 可以吃对方棋子
                break  # 碰到棋子就不能继续
            nr += dr
            nc += dc
    return moves


def _get_cannon_moves(board, row, col, color):
    """炮：走子如车，吃子需跳过恰好一个棋子（炮架）"""
    moves = []
    directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]
    for dr, dc in directions:
        nr, nc = row + dr, col + dc
        # 第一段：移动（不跳过棋子）
        while board.in_bounds(nr, nc):
            target = board.get_piece(nr, nc)
            if target == 0:
                moves.append((nr, nc))
            else:
                # 找到一个炮架，跳过它寻找吃子目标
                nr += dr
                nc += dc
                break
            nr += dr
            nc += dc

        # 第二段：跳过一个棋子后寻找可吃的目标
        while board.in_bounds(nr, nc):
            target = board.get_piece(nr, nc)
            if target != 0:
                if board.get_piece_color(target) != color:
                    moves.append((nr, nc))  # 吃子
                break  # 第一个棋子就是目标，吃完/碰己方棋子后停止
            nr += dr
            nc += dc
    return moves


def _get_pawn_moves(board, row, col, color):
    """兵/卒：过河前只能向前，过河后可左右但不能后退"""
    moves = []
    if color == RED:
        forward = -1  # 红方向上是 row 减小
    else:
        forward = 1   # 黑方向下是 row 增大

    # 向前一步
    nr, nc = row + forward, col
    if board.in_bounds(nr, nc):
        target = board.get_piece(nr, nc)
        if target == 0 or board.get_piece_color(target) != color:
            moves.append((nr, nc))

    # 过河后才能左右移动
    if board.has_crossed_river(row, color):
        for dc in (-1, 1):
            nr, nc = row, col + dc
            if board.in_bounds(nr, nc):
                target = board.get_piece(nr, nc)
                if target == 0 or board.get_piece_color(target) != color:
                    moves.append((nr, nc))

    return moves
