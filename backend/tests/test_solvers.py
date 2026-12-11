"""Tests for Minimal AI and CSP Exact Probability Solver."""

from minesweeper.benchmark import run_single_benchmark
from minesweeper.game import GameStatus, MinesweeperGame
from minesweeper.solvers import CSPSolver, MinimalSolver


def test_csp_solves_1_2_1_subset_pattern():
    """Classic 1-2-1 horizontal pattern on a 3x5 board forces mines under both 1s and safe under 2."""
    game = MinesweeperGame(rows=3, cols=5, mines=2, seed=1)
    # Manually set up deterministic board:
    # Row 0: .  M  .  M  .   -> hidden
    # Row 1: 1  1  2  1  1   -> revealed
    # Row 2: 0  0  0  0  0   -> revealed
    game._mines = {(0, 1), (0, 3)}
    game._mines_placed = True
    game._numbers = [
        [1, -1, 2, -1, 1],
        [1, 1, 2, 1, 1],
        [0, 0, 0, 0, 0],
    ]
    game.revealed = {(1, c) for c in range(5)} | {(2, c) for c in range(5)}
    game.status = GameStatus.PLAYING

    solver = CSPSolver()
    res = solver.analyze(game, compute_heatmap=True)
    assert (0, 2) in res.safe_cells
    assert (0, 0) in res.safe_cells
    assert (0, 4) in res.safe_cells
    assert (0, 1) in res.mine_cells
    assert (0, 3) in res.mine_cells
    assert res.recommended_move.action == "reveal"
    assert res.recommended_move.mine_probability == 0.0


def test_csp_handles_user_misplaced_flag_gracefully():
    game = MinesweeperGame.from_preset("beginner", seed=10)
    game.reveal(4, 4)
    # Place a deliberately wrong flag on a safe hidden cell adjacent to a revealed tile
    for r in range(game.rows):
        for c in range(game.cols):
            if (r, c) not in game.revealed and (r, c) not in game._mines:
                game.set_flag(r, c, True)
                break
        else:
            continue
        break

    res = CSPSolver().analyze(game, compute_heatmap=True)
    assert res.recommended_move.action in ("reveal", "flag")


def test_csp_significantly_outperforms_minimal_on_beginner():
    minimal_stats = run_single_benchmark("minimal", "beginner", num_games=15, base_seed=100)
    csp_stats = run_single_benchmark("csp", "beginner", num_games=15, base_seed=100)
    assert csp_stats.win_rate > minimal_stats.win_rate
    assert csp_stats.win_rate >= 0.75


def test_minimal_solver_clears_5x5_starter():
    stats = run_single_benchmark("minimal", "easy", num_games=10, base_seed=20)
    assert stats.wins >= 8
