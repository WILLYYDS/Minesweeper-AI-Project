"""Tests for the core Minesweeper game engine."""

import pytest

from minesweeper.game import GameStatus, MinesweeperGame


def test_first_click_is_always_safe_zero_zone():
    game = MinesweeperGame.from_preset("beginner", seed=123)
    revealed = game.reveal(4, 4)
    assert game.status in (GameStatus.PLAYING, GameStatus.WON)
    assert game.visible_value(4, 4) == 0
    assert len(revealed) >= 9


def test_flag_and_chord_mechanics():
    game = MinesweeperGame(rows=5, cols=5, mines=1, seed=7)
    game.reveal(0, 0)
    # Find the single mine via internal state for deterministic test verification
    mine_pos = next(iter(game._mines))
    assert game.toggle_flag(*mine_pos) is True
    assert mine_pos in game.flagged

    # Find a revealed numbered neighbor of the mine and chord it
    for nr, nc in game.neighbors(*mine_pos):
        if (nr, nc) in game.revealed and (game.visible_value(nr, nc) or 0) > 0:
            game.chord(nr, nc)
            break

    assert game.status in (GameStatus.PLAYING, GameStatus.WON)


def test_serialization_hides_mines_until_game_over():
    game = MinesweeperGame.from_preset("beginner", seed=99)
    game.reveal(0, 0)
    data = game.to_dict()
    assert data["status"] == "playing"
    board = data["board"]
    # No hidden cell should expose isMine=True while playing
    for row in board:
        for cell in row:
            assert cell["isMine"] is False

    # Trigger explosion
    mine_r, mine_c = next(iter(game._mines))
    game.reveal(mine_r, mine_c)
    over_data = game.to_dict()
    assert over_data["status"] == "lost"
    assert over_data["board"][mine_r][mine_c]["isExploded"] is True
    assert over_data["board"][mine_r][mine_c]["isMine"] is True


def test_invalid_dimensions_raise():
    with pytest.raises(ValueError):
        MinesweeperGame(rows=2, cols=2, mines=1)
    with pytest.raises(ValueError):
        MinesweeperGame(rows=5, cols=5, mines=25)
