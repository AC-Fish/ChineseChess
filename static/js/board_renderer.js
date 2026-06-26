/**
 * 棋盘渲染模块 —— 使用 Canvas 绘制棋盘和棋子
 */

// 棋盘绘制参数
const BOARD_PADDING = 40;
const CELL_SIZE = 52;
const PIECE_RADIUS = 23;

// 棋子中文名映射
const PIECE_CHARS = {
    1: '帅', '-1': '将',
    2: '仕', '-2': '士',
    3: '相', '-3': '象',
    4: '馬', '-4': '馬',
    5: '車', '-5': '車',
    6: '炮', '-6': '砲',
    7: '兵', '-7': '卒',
};

class BoardRenderer {
    constructor(canvasId) {
        this.canvas = document.getElementById(canvasId);
        this.ctx = this.canvas.getContext('2d');
        this.selectedRow = -1;
        this.selectedCol = -1;
        this.validMoves = [];  // 合法走法高亮
        this.lastMove = null;  // {from: [r,c], to: [r,c]} 上一步走法高亮
    }

    /** 将棋盘坐标转为像素坐标 */
    boardToPixel(row, col) {
        return {
            x: BOARD_PADDING + col * CELL_SIZE,
            y: BOARD_PADDING + row * CELL_SIZE,
        };
    }

    /** 将像素坐标转为最近的棋盘坐标 */
    pixelToBoard(px, py) {
        const col = Math.round((px - BOARD_PADDING) / CELL_SIZE);
        const row = Math.round((py - BOARD_PADDING) / CELL_SIZE);
        if (col < 0 || col > 8 || row < 0 || row > 9) return null;
        return { row, col };
    }

    /** 绘制完整棋盘 */
    draw(grid, currentPlayer) {
        const ctx = this.ctx;
        const w = this.canvas.width;
        const h = this.canvas.height;

        // 背景
        ctx.fillStyle = '#f5deb3';
        ctx.fillRect(0, 0, w, h);

        this._drawGrid(ctx);
        this._drawRiver(ctx);
        this._drawPalace(ctx);
        this._drawHighlights(ctx);
        this._drawPieces(ctx, grid);
    }

    /** 绘制网格线 */
    _drawGrid(ctx) {
        ctx.strokeStyle = '#4a3728';
        ctx.lineWidth = 1;

        // 横线
        for (let row = 0; row <= 9; row++) {
            const y = BOARD_PADDING + row * CELL_SIZE;
            ctx.beginPath();
            ctx.moveTo(BOARD_PADDING, y);
            ctx.lineTo(BOARD_PADDING + 8 * CELL_SIZE, y);
            ctx.stroke();
        }

        // 竖线 — 上半部分和下半部分（河界处断开）
        for (let col = 0; col <= 8; col++) {
            // 上方
            ctx.beginPath();
            ctx.moveTo(BOARD_PADDING + col * CELL_SIZE, BOARD_PADDING);
            ctx.lineTo(BOARD_PADDING + col * CELL_SIZE, BOARD_PADDING + 4 * CELL_SIZE);
            ctx.stroke();

            // 下方
            ctx.beginPath();
            ctx.moveTo(BOARD_PADDING + col * CELL_SIZE, BOARD_PADDING + 5 * CELL_SIZE);
            ctx.lineTo(BOARD_PADDING + col * CELL_SIZE, BOARD_PADDING + 9 * CELL_SIZE);
            ctx.stroke();
        }

        // 左右边界跨越河界
        ctx.beginPath();
        ctx.moveTo(BOARD_PADDING, BOARD_PADDING + 4 * CELL_SIZE);
        ctx.lineTo(BOARD_PADDING, BOARD_PADDING + 5 * CELL_SIZE);
        ctx.stroke();
        ctx.beginPath();
        ctx.moveTo(BOARD_PADDING + 8 * CELL_SIZE, BOARD_PADDING + 4 * CELL_SIZE);
        ctx.lineTo(BOARD_PADDING + 8 * CELL_SIZE, BOARD_PADDING + 5 * CELL_SIZE);
        ctx.stroke();
    }

    /** 绘制楚河汉界 */
    _drawRiver(ctx) {
        const riverY = BOARD_PADDING + 4.5 * CELL_SIZE;
        ctx.fillStyle = '#4a3728';
        ctx.font = '20px "KaiTi", "STKaiti", "PingFang SC", serif';
        ctx.textAlign = 'center';

        const leftX = BOARD_PADDING + 1.5 * CELL_SIZE;
        const rightX = BOARD_PADDING + 6.5 * CELL_SIZE;

        ctx.fillText('楚  河', leftX, riverY + 7);
        ctx.fillText('汉  界', rightX, riverY + 7);
    }

    /** 绘制九宫格斜线 */
    _drawPalace(ctx) {
        ctx.strokeStyle = '#4a3728';
        ctx.lineWidth = 1;

        // 上方九宫（黑方）
        this._drawPalaceDiagonals(ctx, 0);
        // 下方九宫（红方）
        this._drawPalaceDiagonals(ctx, 7);
    }

    _drawPalaceDiagonals(ctx, startRow) {
        const x1 = BOARD_PADDING + 3 * CELL_SIZE;
        const x2 = BOARD_PADDING + 5 * CELL_SIZE;
        const y1 = BOARD_PADDING + startRow * CELL_SIZE;
        const y2 = BOARD_PADDING + (startRow + 2) * CELL_SIZE;

        ctx.beginPath();
        ctx.moveTo(x1, y1);
        ctx.lineTo(x2, y2);
        ctx.stroke();

        ctx.beginPath();
        ctx.moveTo(x2, y1);
        ctx.lineTo(x1, y2);
        ctx.stroke();
    }

    /** 绘制高亮（选中棋子、合法走法、上一步走子） */
    _drawHighlights(ctx) {
        // 选中棋子高亮
        if (this.selectedRow >= 0 && this.selectedCol >= 0) {
            const { x, y } = this.boardToPixel(this.selectedRow, this.selectedCol);
            ctx.fillStyle = 'rgba(255, 215, 0, 0.5)';
            ctx.beginPath();
            ctx.arc(x, y, PIECE_RADIUS + 2, 0, Math.PI * 2);
            ctx.fill();
        }

        // 合法走法提示
        for (const [r, c] of this.validMoves) {
            const { x, y } = this.boardToPixel(r, c);
            ctx.fillStyle = 'rgba(0, 180, 0, 0.4)';
            ctx.beginPath();
            ctx.arc(x, y, 8, 0, Math.PI * 2);
            ctx.fill();
        }

        // 上一步走子高亮
        if (this.lastMove) {
            for (const pos of [this.lastMove.from, this.lastMove.to]) {
                const { x, y } = this.boardToPixel(pos[0], pos[1]);
                ctx.strokeStyle = 'rgba(255, 100, 0, 0.7)';
                ctx.lineWidth = 2;
                ctx.beginPath();
                ctx.arc(x, y, PIECE_RADIUS + 2, 0, Math.PI * 2);
                ctx.stroke();
            }
        }
    }

    /** 绘制棋子 */
    _drawPieces(ctx, grid) {
        for (let row = 0; row < 10; row++) {
            for (let col = 0; col < 9; col++) {
                const piece = grid[row][col];
                if (piece === 0) continue;
                this._drawPiece(ctx, row, col, piece);
            }
        }
    }

    /** 绘制单个棋子 */
    _drawPiece(ctx, row, col, piece) {
        const { x, y } = this.boardToPixel(row, col);
        const isRed = piece > 0;

        // 棋子阴影
        ctx.fillStyle = 'rgba(0,0,0,0.2)';
        ctx.beginPath();
        ctx.arc(x + 1, y + 2, PIECE_RADIUS, 0, Math.PI * 2);
        ctx.fill();

        // 棋子底色
        const gradient = ctx.createRadialGradient(x - 5, y - 5, 2, x, y, PIECE_RADIUS);
        gradient.addColorStop(0, '#faf0d7');
        gradient.addColorStop(0.7, '#e8d5a3');
        gradient.addColorStop(1, '#c4a35a');
        ctx.fillStyle = gradient;
        ctx.beginPath();
        ctx.arc(x, y, PIECE_RADIUS, 0, Math.PI * 2);
        ctx.fill();

        // 棋子边框
        ctx.strokeStyle = '#8b6914';
        ctx.lineWidth = 2;
        ctx.beginPath();
        ctx.arc(x, y, PIECE_RADIUS, 0, Math.PI * 2);
        ctx.stroke();

        // 内圈
        ctx.strokeStyle = '#8b6914';
        ctx.lineWidth = 1;
        ctx.beginPath();
        ctx.arc(x, y, PIECE_RADIUS - 4, 0, Math.PI * 2);
        ctx.stroke();

        // 棋子文字
        const char = PIECE_CHARS[String(piece)] || '?';
        ctx.fillStyle = isRed ? '#d4380d' : '#1a1a1a';
        ctx.font = `bold ${PIECE_RADIUS}px "KaiTi", "STKaiti", "PingFang SC", serif`;
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        ctx.fillText(char, x, y + 1);
    }

    /** 设置选中状态 */
    setSelected(row, col) {
        this.selectedRow = row;
        this.selectedCol = col;
    }

    /** 清除选中 */
    clearSelection() {
        this.selectedRow = -1;
        this.selectedCol = -1;
    }

    /** 设置合法走法提示 */
    setValidMoves(moves) {
        this.validMoves = moves || [];
    }

    /** 设置上一步走子 */
    setLastMove(from, to) {
        this.lastMove = from && to ? { from, to } : null;
    }
}
