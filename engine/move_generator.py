"""合法走法生成 + 将军/将死/和棋检测"""

from .pieces import get_raw_moves


def get_legal_moves(board, row, col):
    """获取某位置棋子的所有合法走法（走后不会导致己方被将）"""
    piece = board.get_piece(row, col)
    if piece == 0:
        return []
    color = board.get_piece_color(piece)
    raw_moves = get_raw_moves(board, row, col)
    legal = []
    for to_row, to_col in raw_moves:
        # 模拟走一步，检查走后是否导致己方被将或飞将
        board.make_move(row, col, to_row, to_col)
        if not is_in_check(board, color) and not is_flying_general(board):
            legal.append((to_row, to_col))
        board.undo_move()
    return legal


def get_all_legal_moves(board, color):
    """获取指定颜色的所有合法走法，返回 [(from_row, from_col, to_row, to_col), ...]"""
    all_moves = []
    pieces = board.get_all_pieces(color)
    for row, col, _ in pieces:
        moves = get_legal_moves(board, row, col)
        for to_row, to_col in moves:
            all_moves.append((row, col, to_row, to_col))
    return all_moves


def is_in_check(board, color):
    """检查指定颜色是否被将军"""
    # 找到己方将/帅的位置
    king_pos = board.find_king(color)
    if king_pos is None:
        return False  # 理论上不会发生

    # 检查对方是否有棋子能攻击到将/帅
    opponent_color = -color
    opponent_pieces = board.get_all_pieces(opponent_color)
    for row, col, _ in opponent_pieces:
        raw_moves = get_raw_moves(board, row, col)
        if king_pos in raw_moves:
            return True
    return False


def is_flying_general(board):
    """检查是否存在飞将（两将同列且无遮挡）"""
    red_king = board.find_king(1)
    black_king = board.find_king(-1)
    if red_king is None or black_king is None:
        return False
    if red_king[1] != black_king[1]:
        return False  # 不在同一列
    # 检查两将之间是否有棋子
    col = red_king[1]
    min_row = min(red_king[0], black_king[0])
    max_row = max(red_king[0], black_king[0])
    for r in range(min_row + 1, max_row):
        if board.get_piece(r, col) != 0:
            return False
    return True


def is_checkmate(board, color):
    """检查指定颜色是否被将死（被将军且无合法走法）"""
    if not is_in_check(board, color):
        return False
    return len(get_all_legal_moves(board, color)) == 0


def is_stalemate(board, color):
    """检查指定颜色是否困毙（未被将军但无合法走法）

    在中国象棋中，无棋可走的一方判负，而非国际象棋的和棋。
    """
    if is_in_check(board, color):
        return False
    return len(get_all_legal_moves(board, color)) == 0


def is_threefold_repetition(board):
    """检查是否出现三次重复局面（和棋）"""
    return board.count_repetitions() >= 3


def get_game_result(board):
    """
    检查游戏是否结束。
    返回: None (未结束), 'red_win', 'black_win', 'draw'
    """
    current = board.current_player

    # 先检查飞将（飞将方输 —— 即如果红方走后导致飞将，红方犯规）
    # 这里实际上在 make_move 前已经会过滤掉导致飞将的走法

    # 将死 / 困毙
    if is_checkmate(board, current):
        # current 被将死，对方赢
        return 'black_win' if current == 1 else 'red_win'
    if is_stalemate(board, current):
        # current 困毙，对方赢
        return 'black_win' if current == 1 else 'red_win'

    # 三次重复
    if is_threefold_repetition(board):
        return 'draw'

    return None
