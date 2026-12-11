"""Core Minesweeper game engine with lazy first-click safe mine generation."""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from enum import Enum
import random
import time
from typing import Dict, List, Optional, Set, Tuple

Coord = Tuple[int, int]


class GameStatus(str, Enum):
    READY = "ready"
    PLAYING = "playing"
    WON = "won"
    LOST = "lost"


@dataclass(frozen=True)
class DifficultyPreset:
    key: str
    label: str
    rows: int
    cols: int
    mines: int


PRESETS: Dict[str, DifficultyPreset] = {
    "easy": DifficultyPreset("easy", "5×5 Starter", 5, 5, 1),
    "beginner": DifficultyPreset("beginner", "Beginner (8×8)", 8, 8, 10),
    "intermediate": DifficultyPreset("intermediate", "Intermediate (16×16)", 16, 16, 40),
    "expert": DifficultyPreset("expert", "Expert (16×30)", 16, 30, 99),
}


class MinesweeperGame:
    """Stateful Minesweeper board supporting human play and AI agents."""

    def __init__(
        self,
        rows: int = 16,
        cols: int = 16,
        mines: int = 40,
        seed: Optional[int] = None,
        safe_first_zone: bool = True,
    ) -> None:
        if rows < 3 or cols < 3 or rows > 30 or cols > 40:
            raise ValueError("Board dimensions must be between 3×3 and 30×40.")
        max_mines = rows * cols - 1
        if mines < 1 or mines > max_mines:
            raise ValueError(f"Mine count must be between 1 and {max_mines}.")

        self.rows = rows
        self.cols = cols
        self.total_mines = mines
        self.seed = seed if seed is not None else random.randint(0, 2**31 - 1)
        self.safe_first_zone = safe_first_zone

        self._mines: Set[Coord] = set()
        self._numbers: List[List[int]] = [[0] * cols for _ in range(rows)]
        self.revealed: Set[Coord] = set()
        self.flagged: Set[Coord] = set()
        self.status: GameStatus = GameStatus.READY
        self.exploded_cell: Optional[Coord] = None
        self.moves: int = 0
        self.last_action: Optional[Dict[str, object]] = None
        self.started_at: Optional[float] = None
        self.finished_at: Optional[float] = None
        self._mines_placed: bool = False

    @classmethod
    def from_preset(cls, preset_key: str, seed: Optional[int] = None) -> "MinesweeperGame":
        if preset_key not in PRESETS:
            raise ValueError(f"Unknown preset '{preset_key}'. Choose from: {list(PRESETS)}")
        preset = PRESETS[preset_key]
        return cls(rows=preset.rows, cols=preset.cols, mines=preset.mines, seed=seed)

    def in_bounds(self, r: int, c: int) -> bool:
        return 0 <= r < self.rows and 0 <= c < self.cols

    def neighbors(self, r: int, c: int) -> List[Coord]:
        result: List[Coord] = []
        for dr in (-1, 0, 1):
            nr = r + dr
            if nr < 0 or nr >= self.rows:
                continue
            for dc in (-1, 0, 1):
                if dr == 0 and dc == 0:
                    continue
                nc = c + dc
                if 0 <= nc < self.cols:
                    result.append((nr, nc))
        return result

    def _place_mines(self, first_r: int, first_c: int) -> None:
        rng = random.Random(self.seed)
        excluded: Set[Coord] = {(first_r, first_c)}
        if self.safe_first_zone:
            neighborhood = excluded | set(self.neighbors(first_r, first_c))
            if self.rows * self.cols - len(neighborhood) >= self.total_mines:
                excluded = neighborhood

        candidates = [
            (r, c)
            for r in range(self.rows)
            for c in range(self.cols)
            if (r, c) not in excluded
        ]
        self._mines = set(rng.sample(candidates, self.total_mines))
        self._numbers = [[0] * self.cols for _ in range(self.rows)]
        for mr, mc in self._mines:
            self._numbers[mr][mc] = -1
            for nr, nc in self.neighbors(mr, mc):
                if (nr, nc) not in self._mines:
                    self._numbers[nr][nc] += 1
        self._mines_placed = True

    def is_over(self) -> bool:
        return self.status in (GameStatus.WON, GameStatus.LOST)

    def elapsed_seconds(self) -> float:
        if self.started_at is None:
            return 0.0
        end = self.finished_at if self.finished_at is not None else time.monotonic()
        return round(max(0.0, end - self.started_at), 2)

    def visible_value(self, r: int, c: int) -> Optional[int]:
        """Return revealed adjacent mine count, or None if hidden."""
        if (r, c) in self.revealed:
            return self._numbers[r][c]
        return None

    def reveal(self, r: int, c: int) -> List[Coord]:
        """Reveal cell (r, c) with flood-fill on zeros. Returns newly revealed cells."""
        if not self.in_bounds(r, c):
            raise ValueError(f"Cell ({r}, {c}) out of bounds.")
        if self.is_over() or (r, c) in self.flagged or (r, c) in self.revealed:
            return []

        if not self._mines_placed:
            self._place_mines(r, c)
            self.status = GameStatus.PLAYING
            self.started_at = time.monotonic()

        self.moves += 1
        self.last_action = {"type": "reveal", "row": r, "col": c}

        if (r, c) in self._mines:
            self.exploded_cell = (r, c)
            self.status = GameStatus.LOST
            self.finished_at = time.monotonic()
            return [(r, c)]

        newly_revealed: List[Coord] = []
        queue: deque[Coord] = deque([(r, c)])
        while queue:
            cr, cc = queue.popleft()
            if (cr, cc) in self.revealed or (cr, cc) in self.flagged:
                continue
            self.revealed.add((cr, cc))
            newly_revealed.append((cr, cc))
            if self._numbers[cr][cc] == 0:
                for nr, nc in self.neighbors(cr, cc):
                    if (nr, nc) not in self.revealed and (nr, nc) not in self.flagged:
                        queue.append((nr, nc))

        self._check_win()
        return newly_revealed

    def toggle_flag(self, r: int, c: int) -> bool:
        """Toggle flag on hidden cell (r, c). Returns new flag state."""
        if not self.in_bounds(r, c):
            raise ValueError(f"Cell ({r}, {c}) out of bounds.")
        if self.is_over() or (r, c) in self.revealed:
            return (r, c) in self.flagged

        if (r, c) in self.flagged:
            self.flagged.remove((r, c))
            self.last_action = {"type": "unflag", "row": r, "col": c}
            return False
        self.flagged.add((r, c))
        self.last_action = {"type": "flag", "row": r, "col": c}
        return True

    def set_flag(self, r: int, c: int, value: bool) -> None:
        if not self.in_bounds(r, c):
            raise ValueError(f"Cell ({r}, {c}) out of bounds.")
        if self.is_over() or (r, c) in self.revealed:
            return
        if value:
            self.flagged.add((r, c))
            self.last_action = {"type": "flag", "row": r, "col": c}
        else:
            self.flagged.discard((r, c))
            self.last_action = {"type": "unflag", "row": r, "col": c}

    def chord(self, r: int, c: int) -> List[Coord]:
        """Reveal all unflagged neighbors if surrounding flags equal cell value."""
        if not self.in_bounds(r, c) or self.is_over() or (r, c) not in self.revealed:
            return []
        target = self._numbers[r][c]
        if target <= 0:
            return []
        nbrs = self.neighbors(r, c)
        flagged_nbrs = sum(1 for n in nbrs if n in self.flagged)
        if flagged_nbrs != target:
            return []

        newly_revealed: List[Coord] = []
        for nr, nc in nbrs:
            if (nr, nc) not in self.flagged and (nr, nc) not in self.revealed:
                newly_revealed.extend(self.reveal(nr, nc))
                if self.is_over():
                    break
        return newly_revealed

    def _check_win(self) -> None:
        safe_total = self.rows * self.cols - self.total_mines
        if len(self.revealed) >= safe_total and self.status == GameStatus.PLAYING:
            self.status = GameStatus.WON
            self.finished_at = time.monotonic()
            # Auto-flag remaining mines on victory for clean display
            self.flagged |= self._mines

    def to_dict(self) -> Dict[str, object]:
        """Serialize public board state (mines are hidden until game over)."""
        reveal_all_mines = self.is_over()
        board: List[List[Dict[str, object]]] = []
        for r in range(self.rows):
            row_cells: List[Dict[str, object]] = []
            for c in range(self.cols):
                pos = (r, c)
                is_revealed = pos in self.revealed
                is_flagged = pos in self.flagged
                is_mine = pos in self._mines if reveal_all_mines else False
                cell: Dict[str, object] = {
                    "row": r,
                    "col": c,
                    "state": "revealed" if is_revealed else ("flagged" if is_flagged else "hidden"),
                    "value": self._numbers[r][c] if is_revealed else None,
                    "isMine": is_mine,
                    "isExploded": pos == self.exploded_cell,
                    "isWrongFlag": reveal_all_mines and is_flagged and pos not in self._mines,
                }
                row_cells.append(cell)
            board.append(row_cells)

        safe_total = self.rows * self.cols - self.total_mines
        progress = round(len(self.revealed) / safe_total, 4) if safe_total > 0 else 1.0

        return {
            "rows": self.rows,
            "cols": self.cols,
            "totalMines": self.total_mines,
            "flagsPlaced": len(self.flagged),
            "remainingMines": self.total_mines - len(self.flagged),
            "revealedCount": len(self.revealed),
            "safeTotal": safe_total,
            "progress": progress,
            "status": self.status.value,
            "moves": self.moves,
            "seed": self.seed,
            "elapsedSeconds": self.elapsed_seconds(),
            "lastAction": self.last_action,
            "board": board,
        }
