"""棋子走法规则测试"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from engine.board import Board
from engine.pieces import get_raw_moves
from engine.constants import RED, BLACK


class TestKing:
    def test_king_basic_moves(self):
        board = Board()
        # 红帅初始在 (9,4)，但周围有仕，只能在九宫格内移动
        # 把帅移到空旷位置测试
        board.set_piece(9, 4, 0)
        board.set_piece(8, 4, 1)  # 帅在 (8,4)
        moves = get_raw_moves(board, 8, 4)
        # 上(7,4) 下(9,4) 左(8,3) 右(8,5)
        assert (7, 4) in moves
        assert (9, 4) in moves
        assert (8, 3) in moves
        assert (8, 5) in moves

    def test_king_cannot_leave_palace(self):
        board = Board()
        board.set_piece(9, 4, 0)
        board.set_piece(8, 4, 1)
        # 已经在九宫边界(8,4)，下方(9,4)在九宫格内
        # 上方(7,4)也在九宫
        # 但帅不能走到 row 6
        moves = get_raw_moves(board, 7, 3)  # 这是角落，也走不到 row 6
        for r, c in moves:
            assert 7 <= r <= 9
            assert 3 <= c <= 5


class TestAdvisor:
    def test_advisor_diagonal(self):
        board = Board()
        # 红仕在 (9,3)，只能斜走到 (8,4)
        board.set_piece(9, 4, 0)  # 移开帅
        moves = get_raw_moves(board, 9, 3)
        assert (8, 4) in moves
        # 仕不能直走
        assert (8, 3) not in moves


class TestHorse:
    def test_horse_L_moves(self):
        board = Board()
        # 红马在 (9,1)，可以走到 (7,0) 和 (7,2)
        moves = get_raw_moves(board, 9, 1)
        assert (7, 0) in moves
        assert (7, 2) in moves

    def test_horse_blocked(self):
        board = Board()
        # 在 (8,1) 放一个棋子蹩马脚
        board.set_piece(8, 1, 1)  # 堵住马脚 (8,1)
        moves = get_raw_moves(board, 9, 1)
        # 向上跳被堵，不能走到 (7,0) 和 (7,2)
        assert (7, 0) not in moves
        assert (7, 2) not in moves


class TestRook:
    def test_rook_straight_lines(self):
        board = Board()
        # 把 (9,0) 的红车移到空位 (8,3)
        board.set_piece(9, 0, 0)
        board.set_piece(8, 3, 5)
        moves = get_raw_moves(board, 8, 3)
        # 可以上下左右走，但不能穿越棋子
        assert len(moves) > 0
        # 所有走法必须在同行或同列
        for r, c in moves:
            assert r == 8 or c == 3


class TestCannon:
    def test_cannon_move_like_rook(self):
        board = Board()
        # 清理一行让炮移动
        board.set_piece(7, 1, 0)
        board.set_piece(4, 3, 6)  # 炮在 (4,3)
        # 清理周围的棋子
        for c in range(9):
            if board.get_piece(6, c) == 7:
                board.set_piece(6, c, 0)
        moves = get_raw_moves(board, 4, 3)
        # 应该有一些直线移动
        assert len(moves) > 0

    def test_cannon_capture_over_screen(self):
        board = Board()
        # 清空棋盘，手动构造测试场景
        for r in range(10):
            for c in range(9):
                board.set_piece(r, c, 0)
        # 炮在 (5,3)，黑将在 (0,3)，中间 (2,3) 有棋子做炮架
        board.set_piece(5, 3, 6)   # 红炮
        board.set_piece(2, 3, 7)   # 红兵做炮架
        board.set_piece(0, 3, -1)  # 黑将
        board.current_player = RED
        moves = get_raw_moves(board, 5, 3)
        # 炮应该能隔着 (2,3) 吃到 (0,3)
        assert (0, 3) in moves
        # 但不能直接走到 (0,3) 之前的空位（因为炮走子如车但吃子需炮架）
        # (4,3) (3,3) 是空的，可以走
        assert (4, 3) in moves


class TestPawn:
    def test_pawn_forward_only_before_river(self):
        board = Board()
        # 红兵在 (6,0)，未过河，只能向前 (5,0)
        moves = get_raw_moves(board, 6, 0)
        assert (5, 0) in moves
        assert len(moves) == 1  # 只有前进一步

    def test_pawn_crossed_river(self):
        board = Board()
        # 把红兵放到过河位置 (4,4)
        board.set_piece(6, 4, 0)
        board.set_piece(4, 4, 7)
        moves = get_raw_moves(board, 4, 4)
        # 可以向前 (3,4)，可以左右 (4,3) (4,5)，但不能后退 (5,4)
        assert (3, 4) in moves
        assert (4, 3) in moves
        assert (4, 5) in moves
        assert (5, 4) not in moves


class TestElephant:
    def test_elephant_diagonal_two(self):
        board = Board()
        # 红相在 (9,2)，可以走到 (7,0) 和 (7,4)
        # 先清空象眼 (8,1) 和 (8,3)
        assert board.get_piece(8, 1) == 0  # 象眼空
        assert board.get_piece(8, 3) == 0  # 象眼空
        board.set_piece(9, 4, 0)
        board.set_piece(9, 2, 3)  # 相在 (9,2)
        moves = get_raw_moves(board, 9, 2)
        assert (7, 0) in moves
        assert (7, 4) in moves

    def test_elephant_blocked_eye(self):
        board = Board()
        # 堵住象眼 (8,1)
        board.set_piece(9, 4, 0)
        board.set_piece(9, 2, 3)
        board.set_piece(8, 1, 7)  # 堵住象眼
        moves = get_raw_moves(board, 9, 2)
        assert (7, 0) not in moves  # 象眼被堵
        assert (7, 4) in moves  # 这个方向的象眼 (8,3) 还是空的
