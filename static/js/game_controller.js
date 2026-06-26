/**
 * 游戏控制器 —— 管理游戏状态和交互流程
 */
class GameController {
    constructor(boardRenderer) {
        this.renderer = boardRenderer;
        this.grid = null;
        this.currentPlayer = 1;  // 1=红, -1=黑
        this.playerColor = 1;    // 玩家选择的颜色
        this.difficulty = 'medium';
        this.gameActive = false;
        this.isProcessing = false;  // 等待 AI 响应中
        this.moveCount = 0;

        // 选中的棋子
        this.selectedRow = -1;
        this.selectedCol = -1;

        // Canvas 点击事件
        this.renderer.canvas.addEventListener('click', (e) => this._onCanvasClick(e));
    }

    /** 开始新游戏 */
    async newGame() {
        try {
            const data = await API.newGame(this.difficulty, this.playerColor);
            this._onGameStart(data);
        } catch (err) {
            this._setStatus('创建游戏失败: ' + err.message);
        }
    }

    _onGameStart(data) {
        this.grid = data.board.grid;
        this.currentPlayer = data.board.current_player;
        this.playerColor = data.player_color;
        this.gameActive = true;
        this.moveCount = 0;
        this.isProcessing = false;
        this._clearSelection();
        this.renderer.setLastMove(null, null);

        // 清空走子记录
        document.getElementById('move-log').innerHTML = '';

        if (data.ai_move) {
            // AI 先手走了
            this.renderer.setLastMove(data.ai_move.from, data.ai_move.to);
            this.moveCount++;
            this._addMoveLog('AI', data.ai_move.from, data.ai_move.to);
        }

        this._updateDisplay();
        this._setStatus('你的回合，请走棋');
    }

    /** 处理 Canvas 点击 */
    async _onCanvasClick(e) {
        if (!this.gameActive || this.isProcessing) return;

        const rect = this.renderer.canvas.getBoundingClientRect();
        const scaleX = this.renderer.canvas.width / rect.width;
        const scaleY = this.renderer.canvas.height / rect.height;
        const px = (e.clientX - rect.left) * scaleX;
        const py = (e.clientY - rect.top) * scaleY;
        const pos = this.renderer.pixelToBoard(px, py);

        if (!pos) return;

        const { row, col } = pos;

        if (this.selectedRow >= 0) {
            // 已选中棋子：尝试走到目标位置
            await this._tryMove(this.selectedRow, this.selectedCol, row, col);
        } else {
            // 未选中：尝试选中棋子
            this._trySelect(row, col);
        }
    }

    /** 尝试选中棋子 */
    async _trySelect(row, col) {
        if (!this.grid) return;

        const piece = this.grid[row][col];
        if (piece === 0) return;

        const pieceColor = piece > 0 ? 1 : -1;
        if (pieceColor !== this.playerColor || pieceColor !== this.currentPlayer) {
            return;  // 不能选对方的棋子，或不是你的回合
        }

        // 选中棋子并获取合法走法
        this.selectedRow = row;
        this.selectedCol = col;
        this.renderer.setSelected(row, col);

        try {
            const data = await API.getValidMoves(row, col);
            this.renderer.setValidMoves(data.moves);
        } catch (err) {
            this._clearSelection();
        }

        this._updateDisplay();
    }

    /** 尝试走子 */
    async _tryMove(fromRow, fromCol, toRow, toCol) {
        // 点击自己的棋子 → 切换选中
        const targetPiece = this.grid[toRow][toCol];
        if (targetPiece !== 0 && (targetPiece > 0 ? 1 : -1) === this.playerColor
            && this.currentPlayer === this.playerColor) {
            // 切换到新棋子
            this._clearSelection();
            await this._trySelect(toRow, toCol);
            return;
        }

        // 尝试走子
        this.isProcessing = true;
        try {
            const data = await API.makeMove(fromRow, fromCol, toRow, toCol);

            // 高亮玩家走子
            this.renderer.setLastMove([fromRow, fromCol], [toRow, toCol]);

            this.grid = data.board.grid;
            this.currentPlayer = data.board.current_player;
            this._clearSelection();
            this.moveCount++;
            this._addMoveLog('你', [fromRow, fromCol], [toRow, toCol]);

            // 显示 AI 走子
            if (data.ai_move) {
                // 短暂延迟后显示 AI 走子
                await this._delay(300);
                this.renderer.setLastMove(data.ai_move.from, data.ai_move.to);
                this.grid = data.board.grid;
                this.currentPlayer = data.board.current_player;
                this.moveCount++;
                this._addMoveLog('AI', data.ai_move.from, data.ai_move.to);
            }

            // 检查游戏结果
            if (data.result) {
                this.gameActive = false;
                switch (data.result) {
                    case 'win': this._setStatus('🎉 恭喜，你赢了！'); break;
                    case 'lose': this._setStatus('😞 你输了，AI 获胜'); break;
                    case 'draw': this._setStatus('🤝 和棋！'); break;
                }
            } else if (data.board.is_check) {
                this._setStatus('将军！');
            } else {
                this._setStatus('你的回合，请走棋');
            }

            this._updateDisplay();
        } catch (err) {
            this._setStatus('走子错误: ' + err.message);
            this._clearSelection();
            this._updateDisplay();
        } finally {
            this.isProcessing = false;
        }
    }

    /** 悔棋 */
    async undo() {
        if (!this.gameActive || this.isProcessing) return;

        this.isProcessing = true;
        try {
            const data = await API.undo();
            this.grid = data.board.grid;
            this.currentPlayer = data.board.current_player;
            this._clearSelection();
            this._updateDisplay();

            // 更新走子记录
            const log = document.getElementById('move-log');
            const entries = log.querySelectorAll('.move-entry');
            for (let i = 0; i < 2 && entries.length > 0; i++) {
                const last = log.lastElementChild;
                if (last) last.remove();
            }

            if (this.moveCount > 0) this.moveCount = Math.max(0, this.moveCount - 2);
            this._setStatus('你的回合，请走棋');
        } catch (err) {
            this._setStatus('悔棋失败: ' + err.message);
        } finally {
            this.isProcessing = false;
        }
    }

    _clearSelection() {
        this.selectedRow = -1;
        this.selectedCol = -1;
        this.renderer.clearSelection();
        this.renderer.setValidMoves([]);
    }

    _updateDisplay() {
        if (this.grid) {
            this.renderer.draw(this.grid, this.currentPlayer);
        }
    }

    _setStatus(msg) {
        document.getElementById('status').textContent = msg;
    }

    _addMoveLog(who, from, to) {
        const log = document.getElementById('move-log');
        const entry = document.createElement('div');
        entry.className = 'move-entry';

        const colNames = ['九', '八', '七', '六', '五', '四', '三', '二', '一'];
        const rowNames = ['一', '二', '三', '四', '五', '六', '七', '八', '九', '十'];

        // 传统记谱：列用中文数字，行用数字
        const fromStr = `${colNames[from[1]]}${rowNames[from[0]]}`;
        const toStr = `${colNames[to[1]]}${rowNames[to[0]]}`;

        entry.textContent = `${this.moveCount}. ${who}: ${fromStr} → ${toStr}`;
        log.appendChild(entry);
        log.scrollTop = log.scrollHeight;
    }

    _delay(ms) {
        return new Promise(resolve => setTimeout(resolve, ms));
    }

    setDifficulty(difficulty) {
        this.difficulty = difficulty;
    }

    setPlayerColor(color) {
        this.playerColor = color;
    }
}
