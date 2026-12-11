import React, { useState } from "react";
import { BarChart3, Play, X } from "lucide-react";
import { api } from "../api/client";
import { TRANSLATIONS, type Language } from "../i18n";
import type { BenchmarkResponse, PresetKey } from "../types/game";

interface BenchmarkModalProps {
  lang: Language;
  open: boolean;
  onClose: () => void;
}

export const BenchmarkModal: React.FC<BenchmarkModalProps> = ({ lang, open, onClose }) => {
  const t = TRANSLATIONS[lang];
  const [preset, setPreset] = useState<PresetKey>("beginner");
  const [games, setGames] = useState(20);
  const [seed, setSeed] = useState(42);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<BenchmarkResponse | null>(null);

  if (!open) return null;

  const handleRun = async () => {
    setLoading(true);
    setError(null);
    try {
      const data = await api.runBenchmark({ preset, games, seed });
      setResult(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Benchmark failed");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="modal-backdrop" onClick={onClose}>
      <div
        className="modal-card"
        role="dialog"
        aria-modal="true"
        aria-label={t.benchTitle}
        onClick={(e) => e.stopPropagation()}
      >
        <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between" }}>
          <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
            <BarChart3 size={20} color="#38bdf8" />
            <div>
              <h2 style={{ fontSize: 17, fontWeight: 700 }}>{t.benchTitle}</h2>
              <p style={{ fontSize: 12, color: "var(--text-secondary)" }}>{t.benchSubtitle}</p>
            </div>
          </div>
          <button type="button" className="btn btn-sm" onClick={onClose}>
            <X size={16} />
          </button>
        </div>

        <div style={{ display: "grid", gridTemplateColumns: "2fr 1fr 1fr auto", gap: 10, alignItems: "end" }}>
          <div className="field">
            <label htmlFor="bench-preset">{t.benchDifficulty}</label>
            <select
              id="bench-preset"
              value={preset}
              onChange={(e) => setPreset(e.target.value as PresetKey)}
            >
              <option value="easy">{t.benchPresetOptions.easy}</option>
              <option value="beginner">{t.benchPresetOptions.beginner}</option>
              <option value="intermediate">{t.benchPresetOptions.intermediate}</option>
              <option value="expert">{t.benchPresetOptions.expert}</option>
            </select>
          </div>
          <div className="field">
            <label htmlFor="bench-games">{t.benchGames}</label>
            <input
              id="bench-games"
              type="number"
              min={5}
              max={100}
              value={games}
              onChange={(e) => setGames(Math.min(100, Math.max(5, Number(e.target.value))))}
            />
          </div>
          <div className="field">
            <label htmlFor="bench-seed">{t.benchSeed}</label>
            <input
              id="bench-seed"
              type="number"
              min={0}
              value={seed}
              onChange={(e) => setSeed(Number(e.target.value))}
            />
          </div>
          <button
            type="button"
            className="btn btn-primary"
            disabled={loading}
            onClick={handleRun}
            style={{ height: 35 }}
          >
            <Play size={14} />
            {loading ? t.benchRunning : t.benchRun}
          </button>
        </div>

        {error && <div className="error-banner">{error}</div>}

        {result && (
          <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
            {result.results.map((r) => {
              const isCsp = r.solver === "csp";
              return (
                <div key={r.solver} className="bench-row">
                  <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline" }}>
                    <div>
                      <strong style={{ fontSize: 14 }}>
                        {isCsp ? t.solverCspName : t.solverMinimalName}
                      </strong>
                      <span
                        style={{
                          marginLeft: 10,
                          fontSize: 12,
                          color: "var(--text-secondary)",
                          fontFamily: "var(--font-mono)",
                        }}
                      >
                        {r.wins}/{r.games} {t.benchWins} · {r.losses} {t.benchLost} · {r.stalled}{" "}
                        {t.benchStuck}
                      </span>
                    </div>
                    <strong
                      style={{
                        fontFamily: "var(--font-mono)",
                        fontSize: 18,
                        color: isCsp ? "#34d399" : "#94a3b8",
                      }}
                    >
                      {r.winRate.toFixed(1)}%
                    </strong>
                  </div>

                  <div className="bench-bar-track">
                    <div
                      className="bench-bar-fill"
                      style={{
                        width: `${Math.min(100, r.winRate)}%`,
                        background: isCsp
                          ? "linear-gradient(90deg, #0ea5e9, #10b981)"
                          : "linear-gradient(90deg, #64748b, #94a3b8)",
                      }}
                    />
                  </div>

                  <div
                    style={{
                      display: "flex",
                      gap: 18,
                      fontSize: 12,
                      color: "var(--text-secondary)",
                      fontFamily: "var(--font-mono)",
                    }}
                  >
                    <span>
                      {t.benchAvgTime}: {r.avgTimeMs.toFixed(2)} {t.benchPerGame}
                    </span>
                    <span>
                      {t.benchAvgMoves}: {r.avgMoves.toFixed(1)}
                    </span>
                    <span>
                      {t.benchTotal}: {(r.totalTimeMs / 1000).toFixed(2)}s
                    </span>
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </div>
    </div>
  );
};
