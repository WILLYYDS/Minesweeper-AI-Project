import { useCallback, useEffect, useRef, useState } from "react";
import {
  BarChart3,
  Bomb,
  Clock,
  Flag,
  Footprints,
  Languages,
  MousePointerClick,
  Sparkles,
  Target,
} from "lucide-react";
import { api } from "./api/client";
import { AnalyticsPanel, type MoveLogItem } from "./components/AnalyticsPanel";
import { BenchmarkModal } from "./components/BenchmarkModal";
import { Board } from "./components/Board";
import { ControlPanel, type AutoSpeed } from "./components/ControlPanel";
import { TRANSLATIONS, type Language } from "./i18n";
import type { AnalysisData, GameState, PresetKey, SolverKey } from "./types/game";

const SPEED_CONFIG: Record<AutoSpeed, { delayMs: number; stepsPerTick: number }> = {
  slow: { delayMs: 420, stepsPerTick: 1 },
  normal: { delayMs: 140, stepsPerTick: 1 },
  fast: { delayMs: 35, stepsPerTick: 1 },
  turbo: { delayMs: 25, stepsPerTick: 5 },
};

const LANG_STORAGE_KEY = "minesweeper_ai_lang";

export function App() {
  const [lang, setLang] = useState<Language>(() => {
    try {
      const saved = window.localStorage.getItem(LANG_STORAGE_KEY);
      if (saved === "zh" || saved === "en") return saved;
    } catch {
      // ignore storage errors
    }
    return "zh";
  });
  const t = TRANSLATIONS[lang];

  const [gameId, setGameId] = useState<string | null>(null);
  const [game, setGame] = useState<GameState | null>(null);
  const [analysis, setAnalysis] = useState<AnalysisData | null>(null);
  const [preset, setPreset] = useState<PresetKey | "custom">("intermediate");
  const [customConfig, setCustomConfig] = useState<{ rows: number; cols: number; mines: number } | null>(null);
  const [solver, setSolver] = useState<SolverKey>("csp");
  const [showHeatmap, setShowHeatmap] = useState(true);
  const [showHint, setShowHint] = useState(true);
  const [flagMode, setFlagMode] = useState(false);
  const [autoPlaying, setAutoPlaying] = useState(false);
  const [autoSpeed, setAutoSpeed] = useState<AutoSpeed>("normal");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [moveLog, setMoveLog] = useState<MoveLogItem[]>([]);
  const [benchmarkOpen, setBenchmarkOpen] = useState(false);
  const [displaySeconds, setDisplaySeconds] = useState(0);

  const logCounterRef = useRef(0);
  const autoPlayingRef = useRef(false);
  autoPlayingRef.current = autoPlaying;

  const toggleLanguage = () => {
    setLang((prev) => {
      const next: Language = prev === "zh" ? "en" : "zh";
      try {
        window.localStorage.setItem(LANG_STORAGE_KEY, next);
      } catch {
        // ignore storage errors
      }
      return next;
    });
  };

  const startNewGame = useCallback(
    async (opts?: {
      nextPreset?: PresetKey | "custom";
      custom?: { rows: number; cols: number; mines: number };
      seed?: number;
      nextSolver?: SolverKey;
      nextHeatmap?: boolean;
    }) => {
      setAutoPlaying(false);
      setBusy(true);
      setError(null);
      const targetPreset = opts?.nextPreset ?? preset;
      const targetCustom = opts?.custom ?? customConfig;
      const targetSolver = opts?.nextSolver ?? solver;
      const targetHeatmap = opts?.nextHeatmap ?? showHeatmap;

      try {
        const resp = await api.createGame(
          targetPreset === "custom" && targetCustom
            ? {
                rows: targetCustom.rows,
                cols: targetCustom.cols,
                mines: targetCustom.mines,
                seed: opts?.seed,
                solver: targetSolver,
                includeHeatmap: targetHeatmap,
              }
            : {
                preset: targetPreset === "custom" ? "intermediate" : targetPreset,
                seed: opts?.seed,
                solver: targetSolver,
                includeHeatmap: targetHeatmap,
              }
        );
        setGameId(resp.gameId);
        setGame(resp.game);
        setAnalysis(resp.analysis);
        setMoveLog([]);
        logCounterRef.current = 0;
        setDisplaySeconds(0);
      } catch (err) {
        setError(err instanceof Error ? err.message : "Failed to connect to Python backend.");
      } finally {
        setBusy(false);
      }
    },
    [preset, customConfig, solver, showHeatmap]
  );

  // Initial game creation
  useEffect(() => {
    void startNewGame({ nextPreset: "intermediate" });
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  // Live timer while playing
  useEffect(() => {
    if (!game) return;
    if (game.status !== "playing") {
      setDisplaySeconds(Math.floor(game.elapsedSeconds));
      return;
    }
    const base = game.elapsedSeconds;
    const syncedAt = Date.now();
    const timer = window.setInterval(() => {
      const delta = (Date.now() - syncedAt) / 1000;
      setDisplaySeconds(Math.floor(base + delta));
    }, 250);
    return () => window.clearInterval(timer);
  }, [game?.status, game?.elapsedSeconds, gameId]);

  // Re-analyze when solver or heatmap toggle changes
  const refreshAnalysis = useCallback(
    async (nextSolver: SolverKey, nextHeatmap: boolean) => {
      if (!gameId) return;
      try {
        const res = await api.analyze(gameId, nextSolver, nextHeatmap);
        setAnalysis(res.analysis);
      } catch (err) {
        setError(err instanceof Error ? err.message : "Analysis failed");
      }
    },
    [gameId]
  );

  const handleReveal = async (row: number, col: number) => {
    if (!gameId) return;
    setAutoPlaying(false);
    setBusy(true);
    setError(null);
    try {
      const res = await api.reveal(gameId, row, col, solver, showHeatmap);
      setGame(res.game);
      setAnalysis(res.analysis);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Reveal failed");
    } finally {
      setBusy(false);
    }
  };

  const handleFlag = async (row: number, col: number) => {
    if (!gameId) return;
    setAutoPlaying(false);
    setBusy(true);
    setError(null);
    try {
      const res = await api.toggleFlag(gameId, row, col, solver, showHeatmap);
      setGame(res.game);
      setAnalysis(res.analysis);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Flag failed");
    } finally {
      setBusy(false);
    }
  };

  const handleChord = async (row: number, col: number) => {
    if (!gameId) return;
    setAutoPlaying(false);
    setBusy(true);
    setError(null);
    try {
      const res = await api.chord(gameId, row, col, solver, showHeatmap);
      setGame(res.game);
      setAnalysis(res.analysis);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Chord failed");
    } finally {
      setBusy(false);
    }
  };

  const runAiStep = useCallback(
    async (steps = 1): Promise<boolean> => {
      if (!gameId) return false;
      setBusy(true);
      setError(null);
      try {
        const res = await api.aiStep(gameId, solver, steps, showHeatmap);
        setGame(res.game);
        setAnalysis(res.analysis);
        const executed = res.executedMoves ?? [];
        if (executed.length > 0) {
          const appended: MoveLogItem[] = executed.map((m) => {
            logCounterRef.current += 1;
            return { id: logCounterRef.current, move: m };
          });
          setMoveLog((prev) => [...appended.reverse(), ...prev].slice(0, 30));
        }
        const stopped =
          res.game.status === "won" ||
          res.game.status === "lost" ||
          executed.some((m) => m.action === "leave");
        return !stopped;
      } catch (err) {
        setError(err instanceof Error ? err.message : "AI step failed");
        return false;
      } finally {
        setBusy(false);
      }
    },
    [gameId, solver, showHeatmap]
  );

  // Auto-solve loop
  useEffect(() => {
    if (!autoPlaying) return;
    let cancelled = false;
    let timeoutId: number | undefined;

    const tick = async () => {
      if (cancelled || !autoPlayingRef.current) return;
      const cfg = SPEED_CONFIG[autoSpeed];
      const shouldContinue = await runAiStep(cfg.stepsPerTick);
      if (cancelled) return;
      if (!shouldContinue) {
        setAutoPlaying(false);
        return;
      }
      timeoutId = window.setTimeout(tick, cfg.delayMs);
    };

    timeoutId = window.setTimeout(tick, 30);
    return () => {
      cancelled = true;
      if (timeoutId !== undefined) window.clearTimeout(timeoutId);
    };
  }, [autoPlaying, autoSpeed, runAiStep]);

  // Keyboard shortcuts
  useEffect(() => {
    const onKeyDown = (e: KeyboardEvent) => {
      if (benchmarkOpen) return;
      const tag = (e.target as HTMLElement)?.tagName;
      if (tag === "INPUT" || tag === "SELECT" || tag === "TEXTAREA") return;

      if (e.code === "Space") {
        e.preventDefault();
        if (!autoPlaying && game && game.status !== "won" && game.status !== "lost" && !busy) {
          void runAiStep(1);
        }
      } else if (e.key.toLowerCase() === "p") {
        if (game && game.status !== "won" && game.status !== "lost") {
          setAutoPlaying((v) => !v);
        }
      } else if (e.key.toLowerCase() === "h") {
        setShowHeatmap((prev) => {
          const next = !prev;
          void refreshAnalysis(solver, next);
          return next;
        });
      } else if (e.key.toLowerCase() === "r") {
        void startNewGame();
      }
    };

    window.addEventListener("keydown", onKeyDown);
    return () => window.removeEventListener("keydown", onKeyDown);
  }, [benchmarkOpen, autoPlaying, game, busy, runAiStep, refreshAnalysis, solver, startNewGame]);

  const gameOver = game ? game.status === "won" || game.status === "lost" : false;

  const statusMeta = (() => {
    switch (game?.status) {
      case "won":
        return { text: t.statusWon, cls: "status-won" };
      case "lost":
        return { text: t.statusLost, cls: "status-lost" };
      case "playing":
        return { text: autoPlaying ? t.statusAuto : t.statusPlaying, cls: "status-playing" };
      default:
        return { text: t.statusReady, cls: "status-ready" };
    }
  })();

  return (
    <div className="app-shell">
      <header className="top-bar">
        <div className="brand">
          <div className="brand-icon">
            <Sparkles size={20} />
          </div>
          <div>
            <h1>{t.brandTitle}</h1>
            <p>{t.brandSubtitle}</p>
          </div>
        </div>

        <div className="top-actions">
          <button
            type="button"
            className="btn btn-sm"
            onClick={toggleLanguage}
            title="Switch Language / 切换中英文"
          >
            <Languages size={14} />
            {lang === "zh" ? "中文 / EN" : "EN / 中文"}
          </button>

          <button
            type="button"
            className={`btn btn-sm ${flagMode ? "btn-active" : ""}`}
            onClick={() => setFlagMode((v) => !v)}
            title={t.clickToggleTitle}
          >
            {flagMode ? <Flag size={14} /> : <MousePointerClick size={14} />}
            {flagMode ? t.clickFlag : t.clickReveal}
          </button>

          <button
            type="button"
            className="btn btn-primary btn-sm"
            onClick={() => {
              setAutoPlaying(false);
              setBenchmarkOpen(true);
            }}
          >
            <BarChart3 size={14} />
            {t.benchmarkBtn}
          </button>
        </div>
      </header>

      {error && <div className="error-banner">{error}</div>}

      <main className="workspace-grid">
        <section className="card board-panel">
          <div className="hud-strip">
            <div className="hud-metric">
              <span className="hud-label">
                <Bomb size={12} color="#fb7185" />
                {t.minesLeft}
              </span>
              <span className="hud-value">{game ? game.remainingMines : "—"}</span>
              <span className="hud-sub">
                {t.totalLabel}: {game?.totalMines ?? "—"}
              </span>
            </div>

            <div className="hud-metric">
              <span className="hud-label">
                <Target size={12} color="#34d399" />
                {t.cleared}
              </span>
              <span className="hud-value">
                {game ? `${Math.round(game.progress * 100)}%` : "—"}
              </span>
              <span className="hud-sub">
                {game ? `${game.revealedCount} / ${game.safeTotal} ${t.safeUnit}` : "—"}
              </span>
            </div>

            <div className="hud-metric">
              <span className="hud-label">
                <Footprints size={12} color="#38bdf8" />
                {t.moves}
              </span>
              <span className="hud-value">{game ? game.moves : "—"}</span>
              <span className="hud-sub">
                {t.seedLabel}: {game ? game.seed : "—"}
              </span>
            </div>

            <div className="hud-metric">
              <span className="hud-label">
                <Clock size={12} color="#f59e0b" />
                {t.elapsed}
              </span>
              <span className="hud-value">{displaySeconds}s</span>
              <span className="hud-sub">{game ? `${game.rows}×${game.cols}` : "—"}</span>
            </div>
          </div>

          <div className="progress-track">
            <div
              className="progress-fill"
              style={{ width: `${game ? Math.round(game.progress * 100) : 0}%` }}
            />
          </div>

          <div className="board-toolbar">
            <span className={`status-badge ${statusMeta.cls}`}>{statusMeta.text}</span>
            <span style={{ fontSize: 12, color: "var(--text-muted)" }}>{t.shortcuts}</span>
          </div>

          {game ? (
            <Board
              lang={lang}
              game={game}
              analysis={analysis}
              showHeatmap={showHeatmap}
              showHint={showHint}
              flagMode={flagMode}
              busy={busy}
              onReveal={(r, c) => void handleReveal(r, c)}
              onFlag={(r, c) => void handleFlag(r, c)}
              onChord={(r, c) => void handleChord(r, c)}
            />
          ) : (
            <div className="board-stage" style={{ color: "var(--text-secondary)" }}>
              {t.connecting}
            </div>
          )}

          <div className="legend-bar">
            <div className="legend-items">
              <span className="legend-dot">
                <span className="swatch" style={{ background: "#10b981" }} />
                {t.legendSafe}
              </span>
              <span className="legend-dot">
                <span className="swatch" style={{ background: "#f59e0b" }} />
                {t.legendUncertain}
              </span>
              <span className="legend-dot">
                <span className="swatch" style={{ background: "#f43f5e" }} />
                {t.legendMine}
              </span>
              <span className="legend-dot">
                <span
                  className="swatch"
                  style={{ background: "transparent", border: "2px solid #38bdf8" }}
                />
                {t.legendRecommended}
              </span>
            </div>
            <span>
              {t.currentSolver}: {solver === "csp" ? t.solverCspName : t.solverMinimalName}
            </span>
          </div>
        </section>

        <aside className="sidebar">
          <ControlPanel
            lang={lang}
            preset={preset}
            solver={solver}
            autoPlaying={autoPlaying}
            autoSpeed={autoSpeed}
            showHeatmap={showHeatmap}
            showHint={showHint}
            gameOver={gameOver}
            busy={busy}
            currentSeed={game?.seed ?? null}
            onSelectPreset={(p) => {
              setPreset(p);
              setCustomConfig(null);
              void startNewGame({ nextPreset: p });
            }}
            onCreateCustom={(rows, cols, mines) => {
              setPreset("custom");
              setCustomConfig({ rows, cols, mines });
              void startNewGame({ nextPreset: "custom", custom: { rows, cols, mines } });
            }}
            onChangeSolver={(next) => {
              setAutoPlaying(false);
              setSolver(next);
              void refreshAnalysis(next, showHeatmap);
            }}
            onAiStep={() => void runAiStep(1)}
            onToggleAutoPlay={() => setAutoPlaying((v) => !v)}
            onChangeSpeed={setAutoSpeed}
            onNewGame={() => void startNewGame()}
            onReplaySeed={() => {
              if (game) void startNewGame({ seed: game.seed });
            }}
            onToggleHeatmap={() => {
              const next = !showHeatmap;
              setShowHeatmap(next);
              void refreshAnalysis(solver, next);
            }}
            onToggleHint={() => setShowHint((v) => !v)}
          />

          <AnalyticsPanel lang={lang} analysis={analysis} moveLog={moveLog} />
        </aside>
      </main>

      <BenchmarkModal lang={lang} open={benchmarkOpen} onClose={() => setBenchmarkOpen(false)} />
    </div>
  );
}

export default App;
