"""中国象棋人机对战 — Flask API"""

import uuid
from flask import Flask, request, jsonify, session, send_from_directory
from engine.board import Board
from engine.constants import RED, BLACK, PIECE_NAMES
from engine.move_generator import (
    get_legal_moves, get_all_legal_moves,
    is_in_check, is_checkmate, is_stalemate, is_threefold_repetition,
)
from engine.ai import get_best_move

app = Flask(__name__, static_folder='static', static_url_path='')
app.secret_key = 'chinese-chess-secret-key-2024'  # 用于 session 加密


# 存储游戏实例的字典: {game_id: {'board': Board, 'difficulty': str, 'ai_color': int}}
games = {}


def get_game():
    """获取当前 session 对应的游戏"""
    game_id = session.get('game_id')
    if game_id and game_id in games:
        return games[game_id]
    return None


def board_to_dict(board):
    """将棋盘转换为可 JSON 序列化的字典"""
    grid = []
    for row in range(10):
        row_data = []
        for col in range(9):
            piece = board.grid[row][col]
            row_data.append(piece)
        grid.append(row_data)

    return {
        'grid': grid,
        'current_player': board.current_player,
        'is_check': is_in_check(board, board.current_player),
    }


@app.route('/')
def index():
    return send_from_directory('static', 'index.html')


@app.route('/api/new_game', methods=['POST'])
def new_game():
    """创建新游戏"""
    data = request.get_json() or {}
    difficulty = data.get('difficulty', 'medium')
    player_color = data.get('player_color', RED)  # 玩家选择的颜色

    game_id = str(uuid.uuid4())[:8]
    board = Board()

    games[game_id] = {
        'board': board,
        'difficulty': difficulty,
        'player_color': player_color,
        'ai_color': -player_color,
    }
    session['game_id'] = game_id

    # 如果 AI 先手（玩家选黑方），AI 先走一步
    ai_move = None
    if player_color == BLACK:
        ai_color = RED
        move = get_best_move(board, ai_color, difficulty)
        if move:
            fr, fc, tr, tc = move
            board.make_move(fr, fc, tr, tc)
            ai_move = {'from': [fr, fc], 'to': [tr, tc]}

    return jsonify({
        'game_id': game_id,
        'board': board_to_dict(board),
        'ai_move': ai_move,
        'player_color': player_color,
        'difficulty': difficulty,
        'result': None,
    })


@app.route('/api/move', methods=['POST'])
def player_move():
    """玩家走一步，AI 自动应招"""
    game = get_game()
    if game is None:
        return jsonify({'error': '没有活跃的游戏，请先创建新游戏'}), 400

    board = game['board']
    difficulty = game['difficulty']
    ai_color = game['ai_color']
    player_color = game['player_color']

    data = request.get_json()
    from_row = data['from'][0]
    from_col = data['from'][1]
    to_row = data['to'][0]
    to_col = data['to'][1]

    # 验证是该玩家走棋
    if board.current_player != player_color:
        return jsonify({'error': '现在不是你的回合'}), 400

    # 验证走法合法性
    piece = board.get_piece(from_row, from_col)
    if piece == 0:
        return jsonify({'error': '该位置没有棋子'}), 400
    if board.get_piece_color(piece) != player_color:
        return jsonify({'error': '不能移动对方的棋子'}), 400

    legal = get_legal_moves(board, from_row, from_col)
    if (to_row, to_col) not in legal:
        return jsonify({'error': '不合法的走法'}), 400

    # 执行玩家走法
    board.make_move(from_row, from_col, to_row, to_col)

    # 检查游戏是否结束
    player_result = _check_result(board, player_color, ai_color)
    # player_result 含义：'win' 玩家赢, 'lose' 玩家输, 'draw' 和棋, None 未结束

    ai_move = None
    if player_result is None:
        # AI 走棋
        move = get_best_move(board, ai_color, difficulty)
        if move:
            fr, fc, tr, tc = move
            board.make_move(fr, fc, tr, tc)
            ai_move = {'from': [fr, fc], 'to': [tr, tc]}

    # 再次检查游戏结束
    result = player_result
    if result is None:
        result = _check_result(board, player_color, ai_color)

    return jsonify({
        'board': board_to_dict(board),
        'ai_move': ai_move,
        'result': result,
    })


@app.route('/api/valid_moves', methods=['GET'])
def valid_moves():
    """查询某位置的合法走法"""
    game = get_game()
    if game is None:
        return jsonify({'error': '没有活跃的游戏'}), 400

    board = game['board']
    row = int(request.args.get('row'))
    col = int(request.args.get('col'))
    moves = get_legal_moves(board, row, col)
    return jsonify({'moves': [[r, c] for r, c in moves]})


@app.route('/api/game_state', methods=['GET'])
def game_state():
    """获取当前游戏状态"""
    game = get_game()
    if game is None:
        return jsonify({'error': '没有活跃的游戏'}), 400

    board = game['board']
    result = _check_result(board, game['player_color'], game['ai_color'])
    return jsonify({
        'board': board_to_dict(board),
        'result': result,
        'difficulty': game['difficulty'],
        'player_color': game['player_color'],
    })


@app.route('/api/undo', methods=['POST'])
def undo():
    """悔棋（人机模式悔两步）"""
    game = get_game()
    if game is None:
        return jsonify({'error': '没有活跃的游戏'}), 400

    board = game['board']
    # 悔两步：撤销 AI 的走法和玩家的走法
    if len(board.move_history) >= 2:
        board.undo_move()  # 撤销 AI 走法
        board.undo_move()  # 撤销玩家走法
    elif len(board.move_history) >= 1:
        # 如果 AI 先手，开局后玩家还没走，只能悔 AI 那一步
        board.undo_move()

    return jsonify({
        'board': board_to_dict(board),
        'result': None,
    })


def _check_result(board, player_color, ai_color):
    """检查游戏结果（从玩家视角）

    Returns:
        None: 游戏未结束
        'win': 玩家胜利
        'lose': 玩家失败
        'draw': 和棋
    """
    current = board.current_player

    # 将死/困毙
    if is_checkmate(board, current) or is_stalemate(board, current):
        if current == player_color:
            return 'lose'
        else:
            return 'win'

    # 三次重复和棋
    if is_threefold_repetition(board):
        return 'draw'

    return None


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=8080)
