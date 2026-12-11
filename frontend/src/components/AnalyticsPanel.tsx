import React from "react";
import { Activity, AlertTriangle, BrainCircuit } from "lucide-react";
import { formatMoveReason, TRANSLATIONS, type Language } from "../i18n";
import type { AnalysisData, ExecutedMove } from "../types/game";

export interface MoveLogItem {
  id: number;
  move: ExecutedMove;
}

interface AnalyticsPanelProps {
  lang: Language;
  analysis: AnalysisData | null;
  moveLog: MoveLogItem[];
}

export const AnalyticsPanel: React.FC<AnalyticsPanelProps> = ({ lang, analysis, moveLog }) => {
  const t = TRANSLATIONS[lang];
  const rec = analysis?.recommendedMove;
  const meta = rec
    ? t.strategies[rec.strategy] ?? { label: rec.strategy, tone: "chip-accent" }
    : { label: lang === "zh" ? "就绪" : "Ready", tone: "chip-accent" };

  return (
    <div className="card">
      <div className="section-title">
        <span>{t.reasoningTitle}</span>
        <BrainCircuit size={15} />
      </div>

      <div className="reason-box">
        <div style={{ display: "flex", alignItems: "center", justifyContent: "space-between", gap: 8 }}>
          <span className={`strategy-chip ${meta.tone}`}>{meta.label}</span>
          {rec && rec.mineProbability !== null && (
            <span
              style={{
                fontFamily: "var(--font-mono)",
                fontSize: 11,
                color: "var(--text-secondary)",
              }}
            >
              {t.riskLabel}: {(rec.mineProbability * 100).toFixed(1)}%
            </span>
          )}
        </div>
        <p className="reason-text">{formatMoveReason(rec, lang)}</p>
        {analysis?.conflictDetected && (
          <div
            style={{
              display: "flex",
              alignItems: "center",
              gap: 6,
              fontSize: 12,
              color: "#fbbf24",
            }}
          >
            <AlertTriangle size={14} />
            {t.conflictWarning}
          </div>
        )}
      </div>

      <div className="telemetry-grid">
        <div className="telemetry-item">
          <span>{t.guaranteedSafe}</span>
          <strong style={{ color: "#34d399" }}>{analysis?.safeCells.length ?? 0}</strong>
        </div>
        <div className="telemetry-item">
          <span>{t.certainMines}</span>
          <strong style={{ color: "#fb7185" }}>{analysis?.mineCells.length ?? 0}</strong>
        </div>
        <div className="telemetry-item">
          <span>{t.frontierComps}</span>
          <strong>
            {analysis?.frontierSize ?? 0} / {analysis?.componentCount ?? 0}
          </strong>
        </div>
        <div className="telemetry-item">
          <span>{t.inferenceTime}</span>
          <strong>{analysis ? `${analysis.elapsedMs.toFixed(1)} ms` : "—"}</strong>
        </div>
      </div>

      <div className="section-title" style={{ marginTop: 16, marginBottom: 8 }}>
        <span>{t.recentDecisions}</span>
        <Activity size={13} />
      </div>

      {moveLog.length === 0 ? (
        <p style={{ fontSize: 12, color: "var(--text-muted)" }}>{t.noDecisionsYet}</p>
      ) : (
        <div className="log-list">
          {moveLog.map((item) => {
            const m = item.move;
            const badge = t.strategies[m.strategy]?.label ?? m.strategy;
            const actionLabel = t.actionNames[m.action] ?? m.action.toUpperCase();
            return (
              <div key={item.id} className="log-entry">
                <div className="log-entry-head">
                  <span>
                    #{item.id} · {actionLabel}
                    {m.row !== null && m.col !== null ? ` (${m.row}, ${m.col})` : ""}
                  </span>
                  <span>{m.elapsedMs.toFixed(1)}ms</span>
                </div>
                <div style={{ fontSize: 11, color: "var(--text-secondary)" }}>{badge}</div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
};
