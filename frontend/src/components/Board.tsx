import React from "react";
import { Bomb, Flag, X } from "lucide-react";
import { TRANSLATIONS, type Language } from "../i18n";
import type { AnalysisData, CellData, GameState } from "../types/game";

interface BoardProps {
  lang: Language;
  game: GameState;
  analysis: AnalysisData | null;
  showHeatmap: boolean;
  showHint: boolean;
  flagMode: boolean;
  busy: boolean;
  onReveal: (row: number, col: number) => void;
  onFlag: (row: number, col: number) => void;
  onChord: (row: number, col: number) => void;
}

function getHeatmapStyle(prob: number): React.CSSProperties {
  if (prob <= 0.001) {
    return {
      background: "linear-gradient(180deg, rgba(16, 185, 129, 0.36), rgba(5, 150, 105, 0.28))",
      borderColor: "rgba(52, 211, 153, 0.6)",
      color: "#6ee7b7",
    };
  }
  if (prob >= 0.999) {
    return {
      background: "linear-gradient(180deg, rgba(244, 63, 94, 0.42), rgba(190, 18, 60, 0.32))",
      borderColor: "rgba(251, 113, 133, 0.65)",
      color: "#fda4af",
    };
  }
  // Interpolate green -> amber -> red
  const hue = Math.round((1 - Math.min(1, Math.max(0, prob))) * 125);
  return {
    background: `hsla(${hue}, 78%, 42%, 0.28)`,
    borderColor: `hsla(${hue}, 82%, 58%, 0.48)`,
    color: `hsl(${hue}, 95%, 80%)`,
  };
}

function computeCellSize(cols: number): number {
  if (cols <= 8) return 46;
  if (cols <= 16) return 34;
  if (cols <= 24) return 29;
  return 26;
}

export const Board: React.FC<BoardProps> = ({
  lang,
  game,
  analysis,
  showHeatmap,
  showHint,
  flagMode,
  busy,
  onReveal,
  onFlag,
  onChord,
}) => {
  const t = TRANSLATIONS[lang];
  const cellSize = computeCellSize(game.cols);
  const rec = analysis?.recommendedMove;
  const gameOver = game.status === "won" || game.status === "lost";

  const handleLeftClick = (cell: CellData) => {
    if (busy || gameOver) return;
    if (cell.state === "revealed") {
      if (cell.value && cell.value > 0) {
        onChord(cell.row, cell.col);
      }
      return;
    }
    if (flagMode) {
      onFlag(cell.row, cell.col);
    } else if (cell.state === "hidden") {
      onReveal(cell.row, cell.col);
    }
  };

  const handleContextMenu = (e: React.MouseEvent, cell: CellData) => {
    e.preventDefault();
    if (busy || gameOver || cell.state === "revealed") return;
    onFlag(cell.row, cell.col);
  };

  return (
    <div className="board-stage">
      <div
        className="board-grid"
        style={{
          gridTemplateColumns: `repeat(${game.cols}, ${cellSize}px)`,
        }}
        role="grid"
        aria-label="Minesweeper Board"
      >
        {game.board.flat().map((cell) => {
          const key = `${cell.row},${cell.col}`;
          const prob = analysis?.probabilities[key];
          const isRecommended =
            showHint &&
            !gameOver &&
            rec &&
            rec.row === cell.row &&
            rec.col === cell.col &&
            (rec.action === "reveal" || rec.action === "flag");
          const isLast =
            game.lastAction &&
            game.lastAction.row === cell.row &&
            game.lastAction.col === cell.col;

          const classes = ["cell"];
          let inlineStyle: React.CSSProperties = {
            width: cellSize,
            height: cellSize,
            fontSize: cellSize >= 40 ? 17 : cellSize >= 32 ? 14 : 12,
          };

          if (cell.isExploded) {
            classes.push("cell-exploded");
          } else if (cell.isWrongFlag) {
            classes.push("cell-wrong-flag");
          } else if (gameOver && cell.isMine && cell.state !== "flagged") {
            classes.push("cell-mine");
          } else if (cell.state === "revealed") {
            classes.push("cell-revealed");
            if (cell.value && cell.value > 0) {
              classes.push(`num-${cell.value}`, "cell-chordable");
            }
          } else if (cell.state === "flagged") {
            classes.push("cell-flagged");
          } else {
            classes.push("cell-hidden");
            if (showHeatmap && prob !== undefined && !gameOver) {
              inlineStyle = { ...inlineStyle, ...getHeatmapStyle(prob) };
            }
          }

          if (isRecommended) {
            classes.push(rec.action === "flag" ? "cell-recommended-mine" : "cell-recommended");
          }
          if (isLast && !gameOver) {
            classes.push("cell-last");
          }

          const iconSize = cellSize >= 40 ? 18 : cellSize >= 32 ? 15 : 13;

          let content: React.ReactNode = null;
          if (cell.isExploded || (gameOver && cell.isMine && cell.state !== "flagged")) {
            content = <Bomb size={iconSize} />;
          } else if (cell.isWrongFlag) {
            content = <X size={iconSize} />;
          } else if (cell.state === "flagged") {
            content = <Flag size={iconSize} />;
          } else if (cell.state === "revealed") {
            content = cell.value && cell.value > 0 ? cell.value : "";
          } else if (showHeatmap && prob !== undefined && !gameOver) {
            const pct = Math.round(prob * 100);
            content = <span className="cell-prob">{pct}%</span>;
          }

          const titleParts = [`(${cell.row}, ${cell.col})`];
          if (cell.state === "hidden" && prob !== undefined && !gameOver) {
            titleParts.push(`${t.tooltipRisk}: ${(prob * 100).toFixed(1)}%`);
          }
          if (isRecommended && rec) {
            titleParts.push(`${t.tooltipRec}: ${t.actionNames[rec.action] ?? rec.action}`);
          }

          return (
            <button
              key={key}
              type="button"
              className={classes.join(" ")}
              style={inlineStyle}
              title={titleParts.join(" · ")}
              onClick={() => handleLeftClick(cell)}
              onContextMenu={(e) => handleContextMenu(e, cell)}
            >
              {content}
            </button>
          );
        })}
      </div>
    </div>
  );
};
