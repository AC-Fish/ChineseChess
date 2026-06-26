/**
 * 入口文件 —— 初始化应用并绑定 UI 事件
 */
(function () {
    const renderer = new BoardRenderer('board');
    const game = new GameController(renderer);

    // 按钮事件绑定
    document.getElementById('btn-new-game').addEventListener('click', () => {
        game.newGame();
    });

    document.getElementById('btn-undo').addEventListener('click', () => {
        game.undo();
    });

    // 难度选择按钮
    document.getElementById('diff-easy').addEventListener('click', function () {
        document.getElementById('diff-easy').classList.add('active');
        document.getElementById('diff-medium').classList.remove('active');
        game.setDifficulty('easy');
    });

    document.getElementById('diff-medium').addEventListener('click', function () {
        document.getElementById('diff-medium').classList.add('active');
        document.getElementById('diff-easy').classList.remove('active');
        game.setDifficulty('medium');
    });

    // 颜色选择按钮
    document.getElementById('color-red').addEventListener('click', function () {
        document.getElementById('color-red').classList.add('active');
        document.getElementById('color-black').classList.remove('active');
        game.setPlayerColor(1);  // RED
    });

    document.getElementById('color-black').addEventListener('click', function () {
        document.getElementById('color-black').classList.add('active');
        document.getElementById('color-red').classList.remove('active');
        game.setPlayerColor(-1);  // BLACK
    });

    // 初始绘制空棋盘，并自动开始一局
    game.newGame();
})();
