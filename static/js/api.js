/**
 * API 通信模块 —— 与 Flask 后端交互
 */
const API = {
    async newGame(difficulty, playerColor) {
        const resp = await fetch('/api/new_game', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ difficulty, player_color: playerColor }),
        });
        if (!resp.ok) throw new Error('创建游戏失败');
        return resp.json();
    },

    async makeMove(fromRow, fromCol, toRow, toCol) {
        const resp = await fetch('/api/move', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ from: [fromRow, fromCol], to: [toRow, toCol] }),
        });
        if (!resp.ok) {
            const err = await resp.json();
            throw new Error(err.error || '走子失败');
        }
        return resp.json();
    },

    async getValidMoves(row, col) {
        const resp = await fetch(`/api/valid_moves?row=${row}&col=${col}`);
        if (!resp.ok) return { moves: [] };
        return resp.json();
    },

    async getGameState() {
        const resp = await fetch('/api/game_state');
        if (!resp.ok) return null;
        return resp.json();
    },

    async undo() {
        const resp = await fetch('/api/undo', { method: 'POST' });
        if (!resp.ok) {
            const err = await resp.json();
            throw new Error(err.error || '悔棋失败');
        }
        return resp.json();
    },
};
