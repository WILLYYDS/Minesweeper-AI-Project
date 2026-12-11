"""Solver registry for Minesweeper AI."""

from __future__ import annotations

from typing import Dict

from .base import AnalysisResult, BaseSolver, SolverMove
from .csp import CSPSolver
from .minimal import MinimalSolver

SOLVER_REGISTRY: Dict[str, type[BaseSolver]] = {
    "csp": CSPSolver,
    "minimal": MinimalSolver,
}


def get_solver(key: str) -> BaseSolver:
    if key not in SOLVER_REGISTRY:
        raise ValueError(f"Unknown solver '{key}'. Choose from: {list(SOLVER_REGISTRY)}")
    return SOLVER_REGISTRY[key]()


__all__ = [
    "AnalysisResult",
    "BaseSolver",
    "CSPSolver",
    "MinimalSolver",
    "SOLVER_REGISTRY",
    "SolverMove",
    "get_solver",
]
