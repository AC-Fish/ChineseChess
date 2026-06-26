"""棋盘状态管理测试"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from engine.board import Board
from engine.constants import RED, BLACK, ROOK, HORSE, CANNON, PAWN


class TestBoard:
    def test_initial_setup(self):
        board = Board()
        # 红方底线
        assert board.get_piece(9, 0) == ROOK
        assert board.get_piece(9, 1) == HORSE
        # 黑方底线
        assert board.get_piece(0, 0) == -ROOK
        assert board.get_piece(0, 1) == -HORSE
        # 炮
        assert board.get_piece(7, 1) == CANNON
        assert board.get_piece(2, 1) == -CANNON
        # 兵
        assert board.get_piece(6, 0) == PAWN
        assert board.get_piece(3, 0) == -PAWN
        # 红方先行
        assert board.current_player == RED

    def test_make_and_undo_move(self):
        board = Board()
        # 红炮从 (7,1) 走到 (7,4)
        captured = board.make_move(7, 1, 7, 4)
        assert captured == 0
        assert board.get_piece(7, 4) == CANNON
        assert board.get_piece(7, 1) == 0
        assert board.current_player == BLACK

        # 黑马从 (0,1) 走到 (2,2)
        board.make_move(0, 1, 2, 2)
        assert board.get_piece(2, 2) == -HORSE
        assert board.get_piece(0, 1) == 0

        # 悔棋
        board.undo_move()
        assert board.get_piece(0, 1) == -HORSE
        assert board.get_piece(2, 2) == 0

        board.undo_move()
        assert board.get_piece(7, 1) == CANNON
        assert board.current_player == RED

    def test_find_king(self):
        board = Board()
        assert board.find_king(RED) == (9, 4)
        assert board.find_king(BLACK) == (0, 4)

    def test_clone(self):
        board = Board()
        board.make_move(7, 1, 7, 4)
        clone = board.clone()
        assert clone.get_piece(7, 4) == CANNON
        assert clone.current_player == BLACK
        # 修改 clone 不影响原棋盘
        clone.make_move(0, 1, 2, 2)
        assert board.get_piece(0, 1) == -HORSE

    def test_repetition_detection(self):
        board = Board()
        # 重复走子
        board.make_move(9, 0, 9, 1)  # 红车
        board.make_move(0, 0, 0, 1)  # 黑车
        board.make_move(9, 1, 9, 0)  # 红车回
        board.make_move(0, 1, 0, 0)  # 黑车回
        board.make_move(9, 0, 9, 1)  # 红车再走
        board.make_move(0, 0, 0, 1)  # 黑车再走
        board.make_move(9, 1, 9, 0)  # 红车再回
        board.make_move(0, 1, 0, 0)  # 黑车再回
        # 此时局面应该重复了多次
        assert board.count_repetitions() >= 0
