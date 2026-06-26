# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Web-based Chinese Chess (象棋) human-vs-computer application. Python Flask backend with an AI engine using Minimax + Alpha-Beta pruning, and an HTML5 Canvas frontend.

## Commands

```bash
# Install dependencies
python3 -m pip install -r requirements.txt

# Run the app (serves on http://localhost:8080)
python3 app.py

# Run all tests
python3 -m pytest tests/ -v

# Run specific test file
python3 -m pytest tests/test_pieces.py -v
```

## Architecture

```
Browser (HTML5 Canvas)  ←→  Flask REST API (app.py)  ←→  AI Engine (engine/)
```

### Backend: `engine/`

- **`constants.py`** — Board dimensions (10×9), piece IDs (positive=Red, negative=Black), initial layout, piece values
- **`board.py`** — `Board` class: 10×9 grid, `make_move`/`undo_move`, repetition detection via position hashing, clone
- **`pieces.py`** — Raw movement rules for each piece type (`get_raw_moves`). Does NOT check if move leaves own king in check
- **`move_generator.py`** — Legal move generation (`get_legal_moves` filters raw moves through check/flying-general validation). Also: `is_in_check`, `is_checkmate`, `is_stalemate`, `is_flying_general`, `is_threefold_repetition`
- **`evaluator.py`** — Position scoring from Red's perspective. Material value + positional bonus tables for Pawn/Horse/Cannon/Rook
- **`ai.py`** — Minimax with Alpha-Beta pruning. Easy=depth 1, Medium=depth 3. Move ordering: MVV-LVA for captures

### Frontend: `static/`

- **`index.html`** — Main page structure with canvas, difficulty/color selectors, controls
- **`css/style.css`** — Styling for the game UI
- **`js/api.js`** — Fetch wrappers for all REST endpoints
- **`js/board_renderer.js`** — Canvas rendering: grid lines, river text, palace diagonals, pieces as circles with Chinese characters, selection/move highlights
- **`js/game_controller.js`** — Game flow: click-to-select, click-to-move, AI response handling, move log
- **`js/main.js`** — Entry point, button event bindings

### Flask API (`app.py`)

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/api/new_game` | POST | Create game, body: `{difficulty, player_color}` |
| `/api/move` | POST | Player move + AI response, body: `{from: [r,c], to: [r,c]}` |
| `/api/valid_moves` | GET | Legal moves for a position `?row=X&col=Y` |
| `/api/game_state` | GET | Current board and game status |
| `/api/undo` | POST | Undo last two moves (player + AI) |

Game state is stored server-side in a dict keyed by session-based game_id.

## Key Rules Implemented

- **Flying general** (飞将/对面): Two kings cannot face each other on the same column with no pieces between. Enforced in `get_legal_moves`.
- **Stalemate is a loss** in Chinese Chess (unlike international chess).
- **Threefold repetition** → draw.
- All piece-specific rules: horse leg blocking, elephant eye blocking, cannon screen capture, pawn movement before/after crossing river.
