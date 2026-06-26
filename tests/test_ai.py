"""AI 引擎测试"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from engine.board import Board
from engine.ai import get_best_move
from engine.constants import RED, BLACK


class TestAI:
    def test_ai_returns_move(self):
        """AI 应该返回一步合法走法"""
        board = Board()
        move = get_best_move(board, BLACK, difficulty='easy')
        assert move is not None
        from_row, from_col, to_row, to_col = move
        # 验证走法是合法的（起点有黑方棋子）
        piece = board.get_piece(from_row, from_col)
        assert piece < 0  # 黑方棋子

    def test_ai_both_difficulties(self):
        """简单和中等难度都能返回走法"""
        board = Board()
        move_easy = get_best_move(board, BLACK, difficulty='easy')
        assert move_easy is not None

        board2 = Board()
        move_medium = get_best_move(board2, BLACK, difficulty='medium')
        assert move_medium is not None

    def test_ai_red(self):
        """AI 执红方时也能返回走法"""
        board = Board()
        move = get_best_move(board, RED, difficulty='easy')
        assert move is not None
        piece = board.get_piece(move[0], move[1])
        assert piece > 0  # 红方棋子
