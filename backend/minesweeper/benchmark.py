"""CLI and programmatic benchmark runner comparing Minimal AI vs CSP Probability AI."""

from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import dataclass, field
import time
from typing import Dict, List, Optional

from .game import GameStatus, MinesweeperGame, PRESETS
from .solvers import get_solver


@dataclass
class SolverBenchmarkStats:
    solver: str
    preset: str
    games: int
    wins: int
    losses: int
    stalled: int
    win_rate: float
    avg_moves: float
    avg_time_ms: float
    total_time_ms: float
    strategy_counts: Dict[str, int] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, object]:
        return {
            "solver": self.solver,
            "preset": self.preset,
            "games": self.games,
            "wins": self.wins,
            "losses": self.losses,
            "stalled": self.stalled,
            "winRate": round(self.win_rate * 100.0, 2),
            "avgMoves": round(self.avg_moves, 2),
            "avgTimeMs": round(self.avg_time_ms, 2),
            "totalTimeMs": round(self.total_time_ms, 2),
            "strategyCounts": dict(self.strategy_counts),
        }


def run_single_benchmark(
    solver_key: str,
    preset_key: str,
    num_games: int = 20,
    base_seed: int = 42,
) -> SolverBenchmarkStats:
    solver = get_solver(solver_key)
    wins = 0
    losses = 0
    stalled = 0
    total_moves = 0
    strategy_counts: Counter[str] = Counter()

    t_start = time.perf_counter()
    for i in range(num_games):
        game = MinesweeperGame.from_preset(preset_key, seed=base_seed + i)
        max_steps = game.rows * game.cols * 2 + 10
        for _ in range(max_steps):
            if game.is_over():
                break
            res = solver.step(game, compute_heatmap=False)
            strategy_counts[res.recommended_move.strategy] += 1
            if res.recommended_move.action == "leave":
                break

        total_moves += game.moves
        if game.status == GameStatus.WON:
            wins += 1
        elif game.status == GameStatus.LOST:
            losses += 1
        else:
            stalled += 1

    total_ms = (time.perf_counter() - t_start) * 1000.0
    return SolverBenchmarkStats(
        solver=solver_key,
        preset=preset_key,
        games=num_games,
        wins=wins,
        losses=losses,
        stalled=stalled,
        win_rate=wins / num_games if num_games > 0 else 0.0,
        avg_moves=total_moves / num_games if num_games > 0 else 0.0,
        avg_time_ms=total_ms / num_games if num_games > 0 else 0.0,
        total_time_ms=total_ms,
        strategy_counts=dict(strategy_counts),
    )


def compare_solvers(
    preset_key: str,
    num_games: int = 20,
    base_seed: int = 42,
    solvers: Optional[List[str]] = None,
) -> Dict[str, object]:
    solver_keys = solvers or ["minimal", "csp"]
    results = [
        run_single_benchmark(s, preset_key, num_games=num_games, base_seed=base_seed).to_dict()
        for s in solver_keys
    ]
    preset = PRESETS[preset_key]
    return {
        "preset": {
            "key": preset.key,
            "label": preset.label,
            "rows": preset.rows,
            "cols": preset.cols,
            "mines": preset.mines,
        },
        "games": num_games,
        "seed": base_seed,
        "results": results,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Benchmark Minesweeper AI solvers.")
    parser.add_argument(
        "--presets",
        nargs="+",
        default=["easy", "beginner", "intermediate", "expert"],
        choices=list(PRESETS.keys()),
    )
    parser.add_argument("--games", type=int, default=30, help="Games per preset per solver.")
    parser.add_argument("--seed", type=int, default=1000, help="Base random seed.")
    args = parser.parse_args()

    print(f"Benchmarking Minimal AI vs CSP Probability AI ({args.games} games/preset, seed={args.seed})\n")
    header = f"{'Difficulty':<22} | {'Solver':<10} | {'Wins':>9} | {'Win Rate':>9} | {'Avg ms':>8} | {'Avg Moves':>9}"
    print(header)
    print("-" * len(header))

    for preset_key in args.presets:
        label = PRESETS[preset_key].label
        for solver_key in ("minimal", "csp"):
            stats = run_single_benchmark(
                solver_key=solver_key,
                preset_key=preset_key,
                num_games=args.games,
                base_seed=args.seed,
            )
            print(
                f"{label:<22} | {solver_key:<10} | "
                f"{stats.wins:>4}/{stats.games:<4} | "
                f"{stats.win_rate * 100:>8.1f}% | "
                f"{stats.avg_time_ms:>8.2f} | "
                f"{stats.avg_moves:>9.1f}"
            )
        print("-" * len(header))


if __name__ == "__main__":
    main()
