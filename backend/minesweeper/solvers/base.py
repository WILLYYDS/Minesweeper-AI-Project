"""Common data structures and interface for Minesweeper AI solvers."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Dict, List, Literal, Optional, Tuple

from ..game import Coord, MinesweeperGame

ActionType = Literal["reveal", "flag", "leave"]
StrategyTag = Literal[
    "opening",
    "basic_deduction",
    "subset_deduction",
    "backtracking_deduction",
    "global_mine_count",
    "probability_guess",
    "minimal_rule",
    "no_moves",
    "conflict_fallback",
]


@dataclass
class SolverMove:
    action: ActionType
    row: Optional[int] = None
    col: Optional[int] = None
    reason: str = ""
    strategy: StrategyTag = "basic_deduction"
    confidence: float = 1.0  # Probability this move is safe (for reveal) or mine (for flag)
    mine_probability: Optional[float] = None


@dataclass
class AnalysisResult:
    recommended_move: SolverMove
    safe_cells: List[Coord] = field(default_factory=list)
    mine_cells: List[Coord] = field(default_factory=list)
    probabilities: Dict[Coord, float] = field(default_factory=dict)
    frontier_size: int = 0
    component_count: int = 0
    exact_components: int = 0
    elapsed_ms: float = 0.0
    conflict_detected: bool = False

    def to_dict(self) -> Dict[str, object]:
        probs_serialized = {
            f"{r},{c}": round(prob, 4) for (r, c), prob in self.probabilities.items()
        }
        return {
            "recommendedMove": {
                "action": self.recommended_move.action,
                "row": self.recommended_move.row,
                "col": self.recommended_move.col,
                "reason": self.recommended_move.reason,
                "strategy": self.recommended_move.strategy,
                "confidence": round(self.recommended_move.confidence, 4),
                "mineProbability": (
                    round(self.recommended_move.mine_probability, 4)
                    if self.recommended_move.mine_probability is not None
                    else None
                ),
            },
            "safeCells": [{"row": r, "col": c} for r, c in self.safe_cells],
            "mineCells": [{"row": r, "col": c} for r, c in self.mine_cells],
            "probabilities": probs_serialized,
            "frontierSize": self.frontier_size,
            "componentCount": self.component_count,
            "exactComponents": self.exact_components,
            "elapsedMs": round(self.elapsed_ms, 2),
            "conflictDetected": self.conflict_detected,
        }


class BaseSolver(ABC):
    """Abstract base class for Minesweeper AI solvers."""

    key: str = "base"
    name: str = "Base Solver"
    description: str = ""

    @abstractmethod
    def analyze(self, game: MinesweeperGame, compute_heatmap: bool = True) -> AnalysisResult:
        """Analyze current board state and recommend the next move."""

    def step(self, game: MinesweeperGame, compute_heatmap: bool = True) -> AnalysisResult:
        """Analyze the board and apply the recommended move to the game."""
        analysis = self.analyze(game, compute_heatmap=compute_heatmap)
        move = analysis.recommended_move
        if move.action == "reveal" and move.row is not None and move.col is not None:
            game.reveal(move.row, move.col)
        elif move.action == "flag" and move.row is not None and move.col is not None:
            game.set_flag(move.row, move.col, True)
        return analysis
