import React, { useState } from "react";
import {
  Cpu,
  Eye,
  Flame,
  Pause,
  Play,
  RotateCcw,
  SlidersHorizontal,
  Sparkles,
  StepForward,
} from "lucide-react";
import { TRANSLATIONS, type Language } from "../i18n";
import type { PresetKey, SolverKey } from "../types/game";

export type AutoSpeed = "slow" | "normal" | "fast" | "turbo";

interface ControlPanelProps {
  lang: Language;
  preset: PresetKey | "custom";
  solver: SolverKey;
  autoPlaying: boolean;
  autoSpeed: AutoSpeed;
  showHeatmap: boolean;
  showHint: boolean;
  gameOver: boolean;
  busy: boolean;
  currentSeed: number | null;
  onSelectPreset: (preset: PresetKey) => void;
  onCreateCustom: (rows: number, cols: number, mines: number, seed?: number) => void;
  onChangeSolver: (solver: SolverKey) => void;
  onAiStep: () => void;
  onToggleAutoPlay: () => void;
  onChangeSpeed: (speed: AutoSpeed) => void;
  onNewGame: () => void;
  onReplaySeed: () => void;
  onToggleHeatmap: () => void;
  onToggleHint: () => void;
}

const PRESET_KEYS: PresetKey[] = ["easy", "beginner", "intermediate", "expert"];

export const ControlPanel: React.FC<ControlPanelProps> = ({
  lang,
  preset,
  solver,
  autoPlaying,
  autoSpeed,
  showHeatmap,
  showHint,
  gameOver,
  busy,
  currentSeed,
  onSelectPreset,
  onCreateCustom,
  onChangeSolver,
  onAiStep,
  onToggleAutoPlay,
  onChangeSpeed,
  onNewGame,
  onReplaySeed,
  onToggleHeatmap,
  onToggleHint,
}) => {
  const t = TRANSLATIONS[lang];
  const [showCustom, setShowCustom] = useState(false);
  const [customRows, setCustomRows] = useState(12);
  const [customCols, setCustomCols] = useState(16);
  const [customMines, setCustomMines] = useState(32);

  const handleApplyCustom = (e: React.FormEvent) => {
    e.preventDefault();
    const maxMines = Math.max(1, customRows * customCols - 1);
    const clampedMines = Math.min(Math.max(1, customMines), maxMines);
    onCreateCustom(customRows, customCols, clampedMines);
  };

  return (
    <div className="card">
      <div className="section-title">
        <span>{t.difficultyTitle}</span>
        <button
          type="button"
          className="btn btn-sm"
          onClick={() => setShowCustom((v) => !v)}
        >
          <SlidersHorizontal size={13} />
          {t.customBtn}
        </button>
      </div>

      <div className="preset-grid">
        {PRESET_KEYS.map((key) => {
          const item = t.presets[key];
          return (
            <button
              key={key}
              type="button"
              className={`preset-btn ${preset === key ? "active" : ""}`}
              onClick={() => onSelectPreset(key)}
            >
              <span className="preset-name">{item.name}</span>
              <span className="preset-meta">{item.meta}</span>
            </button>
          );
        })}
      </div>

      {showCustom && (
        <form onSubmit={handleApplyCustom}>
          <div className="custom-grid">
            <div className="field">
              <label htmlFor="custom-rows">{t.rowsLabel}</label>
              <input
                id="custom-rows"
                type="number"
                min={3}
                max={30}
                value={customRows}
                onChange={(e) => setCustomRows(Number(e.target.value))}
              />
            </div>
            <div className="field">
              <label htmlFor="custom-cols">{t.colsLabel}</label>
              <input
                id="custom-cols"
                type="number"
                min={3}
                max={40}
                value={customCols}
                onChange={(e) => setCustomCols(Number(e.target.value))}
              />
            </div>
            <div className="field">
              <label htmlFor="custom-mines">{t.minesLabel}</label>
              <input
                id="custom-mines"
                type="number"
                min={1}
                max={Math.max(1, customRows * customCols - 1)}
                value={customMines}
                onChange={(e) => setCustomMines(Number(e.target.value))}
              />
            </div>
          </div>
          <button
            type="submit"
            className="btn btn-primary btn-sm"
            style={{ width: "100%", marginTop: 10 }}
          >
            {t.generateCustom}
          </button>
        </form>
      )}

      <div className="section-title" style={{ marginTop: 18 }}>
        <span>{t.solverTitle}</span>
        <Cpu size={14} />
      </div>

      <div className="solver-switch">
        <button
          type="button"
          className={`preset-btn ${solver === "csp" ? "active" : ""}`}
          onClick={() => onChangeSolver("csp")}
        >
          <span className="preset-name">{t.solverCspShort}</span>
          <span className="preset-meta">{t.solverCspMeta}</span>
        </button>
        <button
          type="button"
          className={`preset-btn ${solver === "minimal" ? "active" : ""}`}
          onClick={() => onChangeSolver("minimal")}
        >
          <span className="preset-name">{t.solverMinimalShort}</span>
          <span className="preset-meta">{t.solverMinimalMeta}</span>
        </button>
      </div>

      <div className="section-title" style={{ marginTop: 18 }}>
        <span>{t.playbackTitle}</span>
      </div>

      <div className="controls-row">
        <button
          type="button"
          className="btn btn-primary"
          disabled={gameOver || busy || autoPlaying}
          onClick={onAiStep}
          title={t.aiStepTitle}
        >
          <StepForward size={15} />
          {t.aiStep}
        </button>
        <button
          type="button"
          className={`btn ${autoPlaying ? "btn-danger" : "btn-success"}`}
          disabled={gameOver}
          onClick={onToggleAutoPlay}
          title={t.autoToggleTitle}
        >
          {autoPlaying ? <Pause size={15} /> : <Play size={15} />}
          {autoPlaying ? t.pause : t.autoSolve}
        </button>
      </div>

      <div className="speed-row">
        {(["slow", "normal", "fast", "turbo"] as AutoSpeed[]).map((spd) => (
          <button
            key={spd}
            type="button"
            className={`speed-pill ${autoSpeed === spd ? "active" : ""}`}
            onClick={() => onChangeSpeed(spd)}
          >
            {t.speeds[spd]}
          </button>
        ))}
      </div>

      <div className="controls-row" style={{ marginTop: 10 }}>
        <button type="button" className="btn" onClick={onNewGame} title={t.newGameTitle}>
          <RotateCcw size={14} />
          {t.newGame}
        </button>
        <button
          type="button"
          className="btn"
          disabled={currentSeed === null}
          onClick={onReplaySeed}
          title={t.sameSeedTitle}
        >
          <Sparkles size={14} />
          {t.sameSeed}
        </button>
      </div>

      <div className="toggle-list">
        <label className="toggle-item">
          <span style={{ display: "inline-flex", alignItems: "center", gap: 8 }}>
            <Flame size={15} color="#f59e0b" />
            {t.heatmapToggle}
          </span>
          <input type="checkbox" checked={showHeatmap} onChange={onToggleHeatmap} />
        </label>
        <label className="toggle-item">
          <span style={{ display: "inline-flex", alignItems: "center", gap: 8 }}>
            <Eye size={15} color="#38bdf8" />
            {t.hintToggle}
          </span>
          <input type="checkbox" checked={showHint} onChange={onToggleHint} />
        </label>
      </div>
    </div>
  );
};
