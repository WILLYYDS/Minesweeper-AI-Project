"""FastAPI REST API for the interactive Minesweeper AI web application."""

from __future__ import annotations

from collections import OrderedDict
from pathlib import Path
from typing import Dict, Literal, Optional
import uuid

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from .benchmark import compare_solvers
from .game import MinesweeperGame, PRESETS
from .solvers import SOLVER_REGISTRY, get_solver

MAX_STORED_GAMES = 128

app = FastAPI(
    title="Minesweeper AI Studio API",
    version="2.0.0",
    description="Interactive Minesweeper engine with CSP exact probability solver and benchmarking.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:4173",
        "http://127.0.0.1:4173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

_games: "OrderedDict[str, MinesweeperGame]" = OrderedDict()


def _store_game(game: MinesweeperGame) -> str:
    game_id = uuid.uuid4().hex[:12]
    _games[game_id] = game
    while len(_games) > MAX_STORED_GAMES:
        _games.popitem(last=False)
    return game_id


def _get_game(game_id: str) -> MinesweeperGame:
    game = _games.get(game_id)
    if game is None:
        raise HTTPException(status_code=404, detail=f"Game '{game_id}' not found.")
    _games.move_to_end(game_id)
    return game


class CreateGameRequest(BaseModel):
    preset: Optional[str] = Field(default="intermediate")
    rows: Optional[int] = Field(default=None, ge=3, le=30)
    cols: Optional[int] = Field(default=None, ge=3, le=40)
    mines: Optional[int] = Field(default=None, ge=1, le=900)
    seed: Optional[int] = None
    solver: Literal["csp", "minimal"] = "csp"
    includeHeatmap: bool = True


class CellActionRequest(BaseModel):
    row: int = Field(ge=0)
    col: int = Field(ge=0)
    solver: Literal["csp", "minimal"] = "csp"
    includeHeatmap: bool = True


class AnalyzeRequest(BaseModel):
    solver: Literal["csp", "minimal"] = "csp"
    includeHeatmap: bool = True


class AIStepRequest(BaseModel):
    solver: Literal["csp", "minimal"] = "csp"
    steps: int = Field(default=1, ge=1, le=50)
    includeHeatmap: bool = True


class BenchmarkRequest(BaseModel):
    preset: Literal["easy", "beginner", "intermediate", "expert"] = "beginner"
    games: int = Field(default=20, ge=5, le=100)
    seed: int = Field(default=42, ge=0, le=1_000_000)


@app.get("/api/health")
def health() -> Dict[str, object]:
    return {
        "status": "ok",
        "presets": [
            {
                "key": p.key,
                "label": p.label,
                "rows": p.rows,
                "cols": p.cols,
                "mines": p.mines,
            }
            for p in PRESETS.values()
        ],
        "solvers": [
            {
                "key": cls.key,
                "name": cls.name,
                "description": cls.description,
            }
            for cls in SOLVER_REGISTRY.values()
        ],
    }


@app.post("/api/games")
def create_game(req: CreateGameRequest) -> Dict[str, object]:
    try:
        if req.rows is not None and req.cols is not None and req.mines is not None:
            game = MinesweeperGame(
                rows=req.rows,
                cols=req.cols,
                mines=req.mines,
                seed=req.seed,
            )
        else:
            preset_key = req.preset or "intermediate"
            game = MinesweeperGame.from_preset(preset_key, seed=req.seed)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    game_id = _store_game(game)
    analysis = get_solver(req.solver).analyze(game, compute_heatmap=req.includeHeatmap)
    return {
        "gameId": game_id,
        "game": game.to_dict(),
        "analysis": analysis.to_dict(),
    }


@app.get("/api/games/{game_id}")
def get_game_state(
    game_id: str,
    solver: Literal["csp", "minimal"] = "csp",
    includeHeatmap: bool = True,
) -> Dict[str, object]:
    game = _get_game(game_id)
    analysis = get_solver(solver).analyze(game, compute_heatmap=includeHeatmap)
    return {
        "gameId": game_id,
        "game": game.to_dict(),
        "analysis": analysis.to_dict(),
    }


@app.post("/api/games/{game_id}/reveal")
def reveal_cell(game_id: str, req: CellActionRequest) -> Dict[str, object]:
    game = _get_game(game_id)
    try:
        revealed = game.reveal(req.row, req.col)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    analysis = get_solver(req.solver).analyze(game, compute_heatmap=req.includeHeatmap)
    return {
        "gameId": game_id,
        "newlyRevealed": [{"row": r, "col": c} for r, c in revealed],
        "game": game.to_dict(),
        "analysis": analysis.to_dict(),
    }


@app.post("/api/games/{game_id}/flag")
def flag_cell(game_id: str, req: CellActionRequest) -> Dict[str, object]:
    game = _get_game(game_id)
    try:
        flagged = game.toggle_flag(req.row, req.col)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    analysis = get_solver(req.solver).analyze(game, compute_heatmap=req.includeHeatmap)
    return {
        "gameId": game_id,
        "flagged": flagged,
        "game": game.to_dict(),
        "analysis": analysis.to_dict(),
    }


@app.post("/api/games/{game_id}/chord")
def chord_cell(game_id: str, req: CellActionRequest) -> Dict[str, object]:
    game = _get_game(game_id)
    try:
        revealed = game.chord(req.row, req.col)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    analysis = get_solver(req.solver).analyze(game, compute_heatmap=req.includeHeatmap)
    return {
        "gameId": game_id,
        "newlyRevealed": [{"row": r, "col": c} for r, c in revealed],
        "game": game.to_dict(),
        "analysis": analysis.to_dict(),
    }


@app.post("/api/games/{game_id}/analyze")
def analyze_board(game_id: str, req: AnalyzeRequest) -> Dict[str, object]:
    game = _get_game(game_id)
    analysis = get_solver(req.solver).analyze(game, compute_heatmap=req.includeHeatmap)
    return {
        "gameId": game_id,
        "analysis": analysis.to_dict(),
    }


@app.post("/api/games/{game_id}/ai-step")
def ai_step(game_id: str, req: AIStepRequest) -> Dict[str, object]:
    game = _get_game(game_id)
    solver = get_solver(req.solver)

    executed_moves = []
    for _ in range(req.steps):
        if game.is_over():
            break
        step_res = solver.step(game, compute_heatmap=False)
        move = step_res.recommended_move
        executed_moves.append(
            {
                "action": move.action,
                "row": move.row,
                "col": move.col,
                "reason": move.reason,
                "strategy": move.strategy,
                "confidence": round(move.confidence, 4),
                "mineProbability": (
                    round(move.mine_probability, 4)
                    if move.mine_probability is not None
                    else None
                ),
                "elapsedMs": round(step_res.elapsed_ms, 2),
            }
        )
        if move.action == "leave":
            break

    next_analysis = solver.analyze(game, compute_heatmap=req.includeHeatmap)
    return {
        "gameId": game_id,
        "executedMoves": executed_moves,
        "game": game.to_dict(),
        "analysis": next_analysis.to_dict(),
    }


@app.post("/api/benchmark")
def run_benchmark_endpoint(req: BenchmarkRequest) -> Dict[str, object]:
    return compare_solvers(
        preset_key=req.preset,
        num_games=req.games,
        base_seed=req.seed,
    )


# Optionally serve built frontend static assets if frontend/dist exists
_FRONTEND_DIST = Path(__file__).resolve().parents[2] / "frontend" / "dist"
if _FRONTEND_DIST.is_dir():
    app.mount("/", StaticFiles(directory=str(_FRONTEND_DIST), html=True), name="frontend")
