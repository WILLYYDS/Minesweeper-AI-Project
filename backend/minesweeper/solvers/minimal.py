"""Minimal AI solver (v1 baseline preserved from original course project)."""

from __future__ import annotations

import time
from typing import Dict, List, Set

from ..game import Coord, GameStatus, MinesweeperGame
from .base import AnalysisResult, BaseSolver, SolverMove


class MinimalSolver(BaseSolver):
    """Rule-based v1 baseline solver: only reasons on revealed 0s and 1s.

    Preserves the original project's Minimal AI behavior for side-by-side
    comparison against the upgraded CSP Probability Solver:
    - Reveals neighbors of 0s (handled automatically on flood-fill, or any unrevealed neighbor).
    - Inspects revealed 1s:
      * If 1 adjacent mine is already flagged -> remaining unrevealed neighbors are safe.
      * If 0 adjacent mines are flagged and only 1 unrevealed neighbor remains -> flag it.
    - Stops (leaves) when no 0/1 rule applies.
    """

    key = "minimal"
    name = "Minimal AI (v1 Baseline)"
    description = "Original simple rule-based solver that only inspects revealed 0 and 1 tiles."

    def analyze(self, game: MinesweeperGame, compute_heatmap: bool = True) -> AnalysisResult:
        t0 = time.perf_counter()

        if game.is_over():
            return AnalysisResult(
                recommended_move=SolverMove(
                    action="leave",
                    reason="Game is already over.",
                    strategy="no_moves",
                    confidence=1.0,
                ),
                elapsed_ms=(time.perf_counter() - t0) * 1000.0,
            )

        if game.status == GameStatus.READY or not game.revealed:
            r, c = game.rows // 2, game.cols // 2
            return AnalysisResult(
                recommended_move=SolverMove(
                    action="reveal",
                    row=r,
                    col=c,
                    reason=f"Opening move at center ({r}, {c}).",
                    strategy="opening",
                    confidence=1.0,
                    mine_probability=0.0,
                ),
                safe_cells=[(r, c)],
                probabilities={(r, c): 0.0} if compute_heatmap else {},
                elapsed_ms=(time.perf_counter() - t0) * 1000.0,
            )

        safe_cells: Set[Coord] = set()
        mine_cells: Set[Coord] = set()
        frontier: Set[Coord] = set()

        for r, c in game.revealed:
            val = game.visible_value(r, c)
            if val is None:
                continue
            nbrs = game.neighbors(r, c)
            unrevealed = [n for n in nbrs if n not in game.revealed and n not in game.flagged]
            flagged = [n for n in nbrs if n in game.flagged]
            if unrevealed and val > 0:
                frontier.update(unrevealed)

            if val == 0 and unrevealed:
                safe_cells.update(unrevealed)
            elif val == 1:
                if len(flagged) == 1 and unrevealed:
                    safe_cells.update(unrevealed)
                elif len(flagged) == 0 and len(unrevealed) == 1:
                    mine_cells.add(unrevealed[0])

        safe_list: List[Coord] = sorted(safe_cells)
        mine_list: List[Coord] = sorted(mine_cells - safe_cells)

        probs: Dict[Coord, float] = {}
        if compute_heatmap:
            for cell in safe_list:
                probs[cell] = 0.0
            for cell in mine_list:
                probs[cell] = 1.0

        if safe_list:
            tr, tc = safe_list[0]
            move = SolverMove(
                action="reveal",
                row=tr,
                col=tc,
                reason=f"Minimal AI rule: neighbor of a satisfied 0/1 tile — ({tr}, {tc}) is safe.",
                strategy="minimal_rule",
                confidence=1.0,
                mine_probability=0.0,
            )
        elif mine_list:
            tr, tc = mine_list[0]
            move = SolverMove(
                action="flag",
                row=tr,
                col=tc,
                reason=f"Minimal AI rule: sole unrevealed neighbor of a '1' tile — flagging ({tr}, {tc}).",
                strategy="minimal_rule",
                confidence=1.0,
                mine_probability=1.0,
            )
        else:
            move = SolverMove(
                action="leave",
                reason="Minimal AI is stuck: no 0/1 local deductions remain (cannot handle higher numbers or probabilities).",
                strategy="no_moves",
                confidence=0.0,
            )

        return AnalysisResult(
            recommended_move=move,
            safe_cells=safe_list,
            mine_cells=mine_list,
            probabilities=probs,
            frontier_size=len(frontier),
            component_count=0,
            exact_components=0,
            elapsed_ms=(time.perf_counter() - t0) * 1000.0,
        )
