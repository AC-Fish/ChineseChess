"""局面评估函数

从红方视角计分：正值表示红方优势，负值表示黑方优势。
"""

from .constants import (
    ROWS, COLS, RED, BLACK,
    KING, ADVISOR, ELEPHANT, HORSE, ROOK, CANNON, PAWN,
    PIECE_VALUES, PAWN_CROSSED_RIVER_BONUS,
)


# === 位置奖励表 (positional bonus tables) ===
# 每个表是 10x9，对应棋盘每个位置的加分值
# 从红方视角编写：row 0 是上方（黑方底线），row 9 是下方（红方底线）

# 兵/卒位置奖励 (红方视角)
# 过河前的兵价值较低，过河后中路的兵最有威胁
PAWN_POS = [
    [0,  0,  0,  0,  0,  0,  0,  0,  0],
    [0,  0,  0,  0,  0,  0,  0,  0,  0],
    [0,  0,  0,  0,  0,  0,  0,  0,  0],
    [0,  0, 10, 15, 20, 15, 10,  0,  0],  # 过河兵
    [0,  0, 15, 25, 35, 25, 15,  0,  0],  # 深入
    [0,  0, 20, 35, 50, 35, 20,  0,  0],  # 逼近九宫
    [5, 10, 20, 30, 40, 30, 20, 10,  5],
    [0,  5, 10, 15, 20, 15, 10,  5,  0],
    [0,  0,  0,  0,  0,  0,  0,  0,  0],
    [0,  0,  0,  0,  0,  0,  0,  0,  0],
]

# 马位置奖励
HORSE_POS = [
    [0,  0,  0,  0,  0,  0,  0,  0,  0],
    [0,  0,  0,  0,  0,  0,  0,  0,  0],
    [0,  5, 10, 15, 15, 15, 10,  5,  0],
    [0, 10, 20, 25, 30, 25, 20, 10,  0],
    [0, 10, 25, 35, 40, 35, 25, 10,  0],  # 马在中心最灵活
    [0, 10, 20, 25, 30, 25, 20, 10,  0],
    [0,  5, 10, 15, 15, 15, 10,  5,  0],
    [0,  0,  5, 10, 10, 10,  5,  0,  0],
    [0,  0,  0,  0,  0,  0,  0,  0,  0],
    [0,  0,  0,  0,  0,  0,  0,  0,  0],
]

# 炮位置奖励
CANNON_POS = [
    [0,  0,  5, 10, 10, 10,  5,  0,  0],
    [0,  5, 10, 15, 15, 15, 10,  5,  0],
    [0,  5, 10, 15, 20, 15, 10,  5,  0],
    [0,  5, 10, 15, 20, 15, 10,  5,  0],
    [0,  5, 10, 15, 20, 15, 10,  5,  0],
    [0,  5, 10, 15, 20, 15, 10,  5,  0],
    [0,  5, 10, 15, 15, 15, 10,  5,  0],
    [0,  0,  5, 10, 10, 10,  5,  0,  0],
    [0,  0,  0,  0,  0,  0,  0,  0,  0],
    [0,  0,  0,  0,  0,  0,  0,  0,  0],
]

# 车位置奖励
ROOK_POS = [
    [0,  5, 10, 15, 15, 15, 10,  5,  0],
    [0, 10, 20, 25, 30, 25, 20, 10,  0],
    [0, 10, 20, 25, 30, 25, 20, 10,  0],
    [0, 10, 20, 25, 30, 25, 20, 10,  0],
    [0, 10, 20, 25, 30, 25, 20, 10,  0],
    [0, 10, 20, 25, 30, 25, 20, 10,  0],
    [0, 10, 20, 25, 30, 25, 20, 10,  0],
    [0, 10, 20, 25, 30, 25, 20, 10,  0],
    [0, 10, 20, 25, 30, 25, 20, 10,  0],
    [0,  5, 10, 15, 15, 15, 10,  5,  0],
]

# 位置表映射
POS_TABLES = {
    PAWN: PAWN_POS,
    HORSE: HORSE_POS,
    CANNON: CANNON_POS,
    ROOK: ROOK_POS,
}


def evaluate(board):
    """评估局面分数（红方视角）

    返回正数表示红优，负数表示黑优。
    """
    score = 0

    for row in range(ROWS):
        for col in range(COLS):
            piece = board.get_piece(row, col)
            if piece == 0:
                continue

            piece_type = abs(piece)
            color = board.get_piece_color(piece)
            sign = 1 if color == RED else -1

            # 棋子基础价值
            value = PIECE_VALUES.get(piece_type, 0)
            score += sign * value

            # 过河兵加分
            if piece_type == PAWN and board.has_crossed_river(row, color):
                score += sign * PAWN_CROSSED_RIVER_BONUS

            # 位置奖励
            if piece_type in POS_TABLES:
                pos_table = POS_TABLES[piece_type]
                if color == RED:
                    # 红方直接使用位置表
                    pos_bonus = pos_table[row][col]
                else:
                    # 黑方需要翻转位置表（对称）
                    pos_bonus = pos_table[ROWS - 1 - row][COLS - 1 - col]
                score += sign * pos_bonus

    return score
