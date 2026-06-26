"""合法走法生成 + 将军/将死检测测试"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from engine.board import Board
from engine.move_generator import (
    get_legal_moves, get_all_legal_moves,
    is_in_check, is_checkmate, is_stalemate,
)
from engine.constants import RED, BLACK, KING, ROOK, CANNON


def _make_empty_board():
    """创建一个空棋盘（所有位置为 0）"""
    board = Board()
    for r in range(10):
        for c in range(9):
            board.set_piece(r, c, 0)
    return board


class TestLegalMoves:
    def test_initial_legal_moves(self):
        """开局时红方应该有合法走法"""
        board = Board()
        moves = get_all_legal_moves(board, RED)
        assert len(moves) > 0

    def test_move_must_not_leave_king_in_check(self):
        """走后不能导致己方被将军（飞将限制：两将间棋子不能离开该列）"""
        board = _make_empty_board()
        board.set_piece(9, 4, 1)   # 红帅
        board.set_piece(5, 4, 5)   # 红车在 (5,4)，处于两将之间
        board.set_piece(0, 4, -1)  # 黑将在同一列
        board.current_player = RED

        # 红车在 (5,4) 两将之间，不能离开第 4 列，否则两帅对面（飞将）
        moves = get_legal_moves(board, 5, 4)
        for r, c in moves:
            assert c == 4, f"红车不能离开第4列，飞将违规。得到走法：({r},{c})"


class TestCheck:
    def test_check_detection(self):
        """检测将军状态"""
        board = _make_empty_board()
        board.set_piece(9, 4, 1)   # 红帅
        board.set_piece(0, 4, -1)  # 黑将
        board.set_piece(5, 4, -5)  # 黑车直面红帅
        board.current_player = RED
        assert is_in_check(board, RED) == True

    def test_no_check(self):
        """无将军状态"""
        board = Board()
        assert is_in_check(board, RED) == False
        assert is_in_check(board, BLACK) == False

    def test_checkmate_scenario(self):
        """将死场景测试：双车杀"""
        board = _make_empty_board()
        board.set_piece(9, 4, 1)   # 红帅
        board.set_piece(0, 3, -1)  # 黑将在 (0,3)
        board.set_piece(0, 0, 5)   # 红车控制黑方底线
        board.set_piece(1, 4, 5)   # 红车控制第4列（将军）
        board.current_player = BLACK
        assert is_in_check(board, BLACK) == True
        assert is_checkmate(board, BLACK) == True
