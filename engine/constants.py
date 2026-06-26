"""中国象棋常量定义"""

# 棋盘尺寸
ROWS = 10  # 横线数 (0-9)
COLS = 9   # 竖线数 (0-8)

# 红方在下方 (row 7-9)，黑方在上方 (row 0-2)
# 河界在 row 4 和 row 5 之间

# 棋子编号 (正数=红方, 负数=黑方)
KING = 1       # 将/帅
ADVISOR = 2    # 仕/士
ELEPHANT = 3   # 相/象
HORSE = 4      # 马
ROOK = 5       # 车
CANNON = 6     # 炮
PAWN = 7       # 兵/卒

# 棋子显示文字
PIECE_NAMES = {
    KING: '帅', -KING: '将',
    ADVISOR: '仕', -ADVISOR: '士',
    ELEPHANT: '相', -ELEPHANT: '象',
    HORSE: '馬', -HORSE: '馬',
    ROOK: '車', -ROOK: '車',
    CANNON: '炮', -CANNON: '砲',
    PAWN: '兵', -PAWN: '卒',
}

# 颜色常量
RED = 1    # 正数 = 红方
BLACK = -1 # 负数 = 黑方

# 初始棋盘布局 (10行 x 9列)
# row 0 是黑方底线 (上方), row 9 是红方底线 (下方)
INITIAL_BOARD = [
    [-ROOK, -HORSE, -ELEPHANT, -ADVISOR, -KING, -ADVISOR, -ELEPHANT, -HORSE, -ROOK],  # row 0
    [0, 0, 0, 0, 0, 0, 0, 0, 0],                                                      # row 1
    [0, -CANNON, 0, 0, 0, 0, 0, -CANNON, 0],                                           # row 2
    [-PAWN, 0, -PAWN, 0, -PAWN, 0, -PAWN, 0, -PAWN],                                   # row 3
    [0, 0, 0, 0, 0, 0, 0, 0, 0],                                                      # row 4 (河界上)
    [0, 0, 0, 0, 0, 0, 0, 0, 0],                                                      # row 5 (河界下)
    [PAWN, 0, PAWN, 0, PAWN, 0, PAWN, 0, PAWN],                                        # row 6
    [0, CANNON, 0, 0, 0, 0, 0, CANNON, 0],                                             # row 7
    [0, 0, 0, 0, 0, 0, 0, 0, 0],                                                      # row 8
    [ROOK, HORSE, ELEPHANT, ADVISOR, KING, ADVISOR, ELEPHANT, HORSE, ROOK],            # row 9
]

# 棋子基础价值（用于评估）
PIECE_VALUES = {
    KING: 10000,
    ADVISOR: 200,
    ELEPHANT: 200,
    HORSE: 400,
    ROOK: 900,
    CANNON: 450,
    PAWN: 100,
}

# 过河兵的附加价值
PAWN_CROSSED_RIVER_BONUS = 100
