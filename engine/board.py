"""棋盘状态管理"""

import copy
from .constants import ROWS, COLS, RED, BLACK, INITIAL_BOARD


class Board:
    """棋盘状态，管理棋子位置、走子历史、重复检测"""

    def __init__(self):
        self.grid = copy.deepcopy(INITIAL_BOARD)
        self.current_player = RED   # 红方先行
        self.move_history = []       # [(row1, col1, row2, col2, captured_piece), ...]
        self.position_history = []   # 局面哈希历史，用于三次重复判和

    def get_piece(self, row, col):
        """获取 (row, col) 位置的棋子，0 表示空"""
        if 0 <= row < ROWS and 0 <= col < COLS:
            return self.grid[row][col]
        return 0

    def set_piece(self, row, col, piece):
        """在 (row, col) 位置放置棋子"""
        self.grid[row][col] = piece

    def get_piece_color(self, piece):
        """获取棋子颜色: RED(1) 或 BLACK(-1), 0 返回 None"""
        if piece > 0:
            return RED
        elif piece < 0:
            return BLACK
        return None

    def in_bounds(self, row, col):
        """检查坐标是否在棋盘内"""
        return 0 <= row < ROWS and 0 <= col < COLS

    def is_in_palace(self, row, col, color):
        """检查坐标是否在指定方的九宫格内"""
        if color == RED:
            return 7 <= row <= 9 and 3 <= col <= 5
        else:
            return 0 <= row <= 2 and 3 <= col <= 5

    def has_crossed_river(self, row, color):
        """检查指定行是否过河（红方视角：row 0-4 为过河，黑方：row 5-9 为过河）"""
        if color == RED:
            return row <= 4
        else:
            return row >= 5

    def make_move(self, from_row, from_col, to_row, to_col):
        """执行一步走法，返回被吃掉的棋子"""
        piece = self.grid[from_row][from_col]
        captured = self.grid[to_row][to_col]
        self.grid[to_row][to_col] = piece
        self.grid[from_row][from_col] = 0
        self.move_history.append((from_row, from_col, to_row, to_col, captured))
        self.position_history.append(self._hash_position())
        self.current_player = -self.current_player
        return captured

    def undo_move(self):
        """悔棋一步，恢复之前的状态"""
        if not self.move_history:
            return
        from_row, from_col, to_row, to_col, captured = self.move_history.pop()
        piece = self.grid[to_row][to_col]
        self.grid[from_row][from_col] = piece
        self.grid[to_row][to_col] = captured
        self.position_history.pop()
        self.current_player = -self.current_player

    def _hash_position(self):
        """生成当前局面的哈希值（用于三次重复判和）"""
        # 将棋盘展平为元组，包含当前走棋方
        flat = tuple(tuple(row) for row in self.grid)
        return (flat, self.current_player)

    def count_repetitions(self):
        """统计当前局面在历史中出现的次数"""
        current_hash = self._hash_position()
        count = sum(1 for h in self.position_history if h == current_hash)
        return count

    def clone(self):
        """深拷贝棋盘"""
        return copy.deepcopy(self)

    def get_all_pieces(self, color):
        """获取指定颜色的所有棋子位置 [(row, col, piece), ...]"""
        pieces = []
        for row in range(ROWS):
            for col in range(COLS):
                piece = self.grid[row][col]
                if piece != 0 and self.get_piece_color(piece) == color:
                    pieces.append((row, col, piece))
        return pieces

    def find_king(self, color):
        """找到指定颜色的将/帅位置，返回 (row, col) 或 None"""
        target = 1 if color == RED else -1
        for row in range(ROWS):
            for col in range(COLS):
                if self.grid[row][col] == target:
                    return (row, col)
        return None
