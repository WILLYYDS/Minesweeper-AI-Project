import type { PresetKey, RecommendedMove } from "./types/game";

export type Language = "zh" | "en";

export const TRANSLATIONS = {
  zh: {
    brandTitle: "扫雷 AI 实验台",
    brandSubtitle: "CSP 约束传播 · 连通分量精确回溯 · 全局组合概率推理",
    clickReveal: "左键：翻开",
    clickFlag: "左键：插旗",
    clickToggleTitle: "切换左键为翻开或插旗（方便触控板操作）",
    benchmarkBtn: "v1 vs v2 基准对比",
    minesLeft: "剩余雷数",
    totalLabel: "总计",
    cleared: "已清除",
    safeUnit: "安全格",
    moves: "步数",
    seedLabel: "种子",
    elapsed: "用时",
    statusReady: "准备就绪 — 首步保证安全",
    statusPlaying: "进行中",
    statusAuto: "AI 自动求解中...",
    statusWon: "全部扫清 — 胜利！",
    statusLost: "触雷爆炸 — 游戏结束",
    shortcuts: "快捷键：Space 单步 · P 自动求解 · H 热力图 · R 新局 · 右键插旗 · 点击数字自动展开",
    connecting: "正在连接 Python AI 后端...",
    legendSafe: "0% 确定安全",
    legendUncertain: "不确定边界",
    legendMine: "100% 确定是雷",
    legendRecommended: "AI 推荐下一步",
    currentSolver: "当前引擎",
    solverCspName: "CSP 概率 AI (v2)",
    solverCspShort: "CSP 概率 AI",
    solverCspMeta: "v2 · 精确 CSP",
    solverMinimalName: "Minimal AI (v1)",
    solverMinimalShort: "Minimal AI",
    solverMinimalMeta: "v1 · 0/1 基线",

    difficultyTitle: "难度与棋盘",
    customBtn: "自定义",
    rowsLabel: "行数",
    colsLabel: "列数",
    minesLabel: "雷数",
    generateCustom: "生成自定义棋盘",
    solverTitle: "AI 求解引擎",
    playbackTitle: "控制与回放",
    aiStep: "AI 单步",
    aiStepTitle: "执行一步 AI 决策 (Space)",
    autoSolve: "自动求解",
    pause: "暂停",
    autoToggleTitle: "开启/暂停 AI 自动求解 (P)",
    newGame: "新开一局",
    newGameTitle: "随机生成新棋盘 (R)",
    sameSeed: "同种子重玩",
    sameSeedTitle: "用当前相同种子重开，方便对比不同 AI 表现",
    heatmapToggle: "概率热力图",
    hintToggle: "高亮推荐下一步",
    speeds: {
      slow: "慢速",
      normal: "正常",
      fast: "快速",
      turbo: "极速",
    },
    presets: {
      easy: { name: "5×5 入门", meta: "5×5 · 1 雷" },
      beginner: { name: "初级", meta: "8×8 · 10 雷" },
      intermediate: { name: "中级", meta: "16×16 · 40 雷" },
      expert: { name: "高级", meta: "16×30 · 99 雷" },
    } as Record<PresetKey, { name: string; meta: string }>,

    reasoningTitle: "AI 推理与状态",
    riskLabel: "触雷风险",
    readyReason: "点击任意格子开始游戏，或点击「AI 单步 / 自动求解」观看 AI 推理过程。",
    conflictWarning: "检测到棋盘上存在相互矛盾的手动插旗。",
    guaranteedSafe: "确定安全格",
    certainMines: "确定地雷数",
    frontierComps: "边界格 / 分量",
    inferenceTime: "单步推理耗时",
    recentDecisions: "近期 AI 决策记录",
    noDecisionsYet: "尚未执行 AI 决策。点击「AI 单步」或「自动求解」查看每一步推理轨迹。",
    actionNames: {
      reveal: "翻开",
      flag: "插旗",
      leave: "停止",
    } as Record<string, string>,
    strategies: {
      opening: { label: "开局落子", tone: "chip-accent" },
      basic_deduction: { label: "约束传播", tone: "chip-safe" },
      subset_deduction: { label: "子集消元", tone: "chip-safe" },
      backtracking_deduction: { label: "精确回溯", tone: "chip-safe" },
      global_mine_count: { label: "全局雷数推导", tone: "chip-safe" },
      probability_guess: { label: "精确概率决策", tone: "chip-warn" },
      minimal_rule: { label: "Minimal 0/1 规则", tone: "chip-accent" },
      no_moves: { label: "无可用步", tone: "chip-danger" },
      conflict_fallback: { label: "旗标冲突兜底", tone: "chip-danger" },
    } as Record<string, { label: string; tone: string }>,

    benchTitle: "AI 算法对比基准测试",
    benchSubtitle: "在完全相同的随机种子棋盘上对比 Minimal AI (v1) 与 CSP 概率 AI (v2)",
    benchDifficulty: "难度",
    benchGames: "局数",
    benchSeed: "起始种子",
    benchRun: "开始测试",
    benchRunning: "测试中...",
    benchWins: "胜",
    benchLost: "负",
    benchStuck: "卡死",
    benchAvgTime: "平均耗时",
    benchPerGame: "ms/局",
    benchAvgMoves: "平均步数",
    benchTotal: "总耗时",
    benchPresetOptions: {
      easy: "5×5 入门（1 雷）",
      beginner: "初级 8×8（10 雷）",
      intermediate: "中级 16×16（40 雷）",
      expert: "高级 16×30（99 雷）",
    } as Record<PresetKey, string>,
    tooltipRisk: "触雷概率",
    tooltipRec: "AI 建议",
  },
  en: {
    brandTitle: "Minesweeper AI Studio",
    brandSubtitle: "CSP Constraint Propagation · Connected-Component Backtracking · Exact Mine Probability",
    clickReveal: "Click: Reveal",
    clickFlag: "Click: Flag",
    clickToggleTitle: "Switch left-click between Reveal and Flag (great for trackpads)",
    benchmarkBtn: "Benchmark v1 vs v2",
    minesLeft: "Mines Left",
    totalLabel: "Total",
    cleared: "Cleared",
    safeUnit: "safe",
    moves: "Moves",
    seedLabel: "Seed",
    elapsed: "Elapsed",
    statusReady: "Ready — First Click Guaranteed Safe",
    statusPlaying: "In Progress",
    statusAuto: "AI Auto-Solving...",
    statusWon: "Board Cleared — Victory!",
    statusLost: "Mine Detonated — Game Over",
    shortcuts: "Shortcuts: Space Step · P Auto · H Heatmap · R New · Right-click Flag · Click Number to Chord",
    connecting: "Connecting to Minesweeper AI backend...",
    legendSafe: "0% Guaranteed Safe",
    legendUncertain: "Uncertain Frontier",
    legendMine: "100% Certain Mine",
    legendRecommended: "AI Recommended Move",
    currentSolver: "Solver",
    solverCspName: "CSP Probability AI (v2)",
    solverCspShort: "CSP Prob AI",
    solverCspMeta: "v2 · Exact CSP",
    solverMinimalName: "Minimal AI (v1)",
    solverMinimalShort: "Minimal AI",
    solverMinimalMeta: "v1 · 0/1 Baseline",

    difficultyTitle: "Difficulty & Board",
    customBtn: "Custom",
    rowsLabel: "Rows",
    colsLabel: "Cols",
    minesLabel: "Mines",
    generateCustom: "Generate Custom Board",
    solverTitle: "AI Solver Engine",
    playbackTitle: "Playback Controls",
    aiStep: "AI Step",
    aiStepTitle: "Execute one AI step (Space)",
    autoSolve: "Auto Solve",
    pause: "Pause",
    autoToggleTitle: "Toggle Auto-Solve (P)",
    newGame: "New Game",
    newGameTitle: "New random board (R)",
    sameSeed: "Same Seed",
    sameSeedTitle: "Restart exact same board seed to compare solvers",
    heatmapToggle: "Probability Heatmap",
    hintToggle: "Highlight Next Move",
    speeds: {
      slow: "SLOW",
      normal: "NORMAL",
      fast: "FAST",
      turbo: "TURBO",
    },
    presets: {
      easy: { name: "5×5 Starter", meta: "5×5 · 1 mine" },
      beginner: { name: "Beginner", meta: "8×8 · 10 mines" },
      intermediate: { name: "Intermediate", meta: "16×16 · 40 mines" },
      expert: { name: "Expert", meta: "16×30 · 99 mines" },
    } as Record<PresetKey, { name: string; meta: string }>,

    reasoningTitle: "AI Reasoning & Telemetry",
    riskLabel: "Risk",
    readyReason: "Click any cell to start, or click AI Step / Auto Solve.",
    conflictWarning: "Detected conflicting manual flags on the board.",
    guaranteedSafe: "Guaranteed Safe",
    certainMines: "Certain Mines",
    frontierComps: "Frontier / Comps",
    inferenceTime: "Inference Time",
    recentDecisions: "Recent AI Decisions",
    noDecisionsYet: "No AI moves executed yet. Use AI Step or Auto Solve to watch the decision trace.",
    actionNames: {
      reveal: "REVEAL",
      flag: "FLAG",
      leave: "STOP",
    } as Record<string, string>,
    strategies: {
      opening: { label: "Opening Move", tone: "chip-accent" },
      basic_deduction: { label: "Constraint Propagation", tone: "chip-safe" },
      subset_deduction: { label: "Subset Elimination", tone: "chip-safe" },
      backtracking_deduction: { label: "Exact Backtracking", tone: "chip-safe" },
      global_mine_count: { label: "Global Mine Count", tone: "chip-safe" },
      probability_guess: { label: "Probability Inference", tone: "chip-warn" },
      minimal_rule: { label: "Minimal 0/1 Rule", tone: "chip-accent" },
      no_moves: { label: "No Moves", tone: "chip-danger" },
      conflict_fallback: { label: "Flag Conflict", tone: "chip-danger" },
    } as Record<string, { label: string; tone: string }>,

    benchTitle: "Head-to-Head AI Benchmark",
    benchSubtitle: "Compare Minimal AI (v1) vs CSP Probability AI (v2) on identical board seeds.",
    benchDifficulty: "Difficulty",
    benchGames: "Games",
    benchSeed: "Seed",
    benchRun: "Run",
    benchRunning: "Running...",
    benchWins: "wins",
    benchLost: "lost",
    benchStuck: "stuck",
    benchAvgTime: "Avg Time",
    benchPerGame: "ms/game",
    benchAvgMoves: "Avg Moves",
    benchTotal: "Total",
    benchPresetOptions: {
      easy: "5×5 Starter (1 mine)",
      beginner: "Beginner 8×8 (10 mines)",
      intermediate: "Intermediate 16×16 (40 mines)",
      expert: "Expert 16×30 (99 mines)",
    } as Record<PresetKey, string>,
    tooltipRisk: "Mine risk",
    tooltipRec: "AI recommends",
  },
};

export function formatMoveReason(move: RecommendedMove | undefined, lang: Language): string {
  if (!move) {
    return TRANSLATIONS[lang].readyReason;
  }
  if (lang === "en") {
    return move.reason;
  }

  const coord = move.row !== null && move.col !== null ? `(${move.row}, ${move.col})` : "";
  const pct = move.mineProbability !== null ? `${(move.mineProbability * 100).toFixed(1)}%` : "";

  switch (move.strategy) {
    case "opening":
      return `开局选择中心位置 ${coord}，最大化首步安全区展开面积。`;
    case "basic_deduction":
      return move.action === "flag"
        ? `单格约束传播：周围剩余雷数等于未知格数，确定 ${coord} 为地雷并插旗。`
        : `单格约束传播：周围地雷已全部确定，${coord} 为 100% 安全格。`;
    case "subset_deduction":
      return move.action === "flag"
        ? `子集消元推导：通过相邻数字约束做差，确定 ${coord} 必为地雷并插旗。`
        : `子集消元推导：通过相邻数字约束做差，证明 ${coord} 为 100% 安全格。`;
    case "backtracking_deduction":
      return move.action === "flag"
        ? `连通分量精确回溯：在所有合法解中 ${coord} 均为地雷，执行插旗。`
        : `连通分量精确回溯：在所有合法解中 ${coord} 均无雷，100% 安全。`;
    case "global_mine_count":
      return move.action === "flag"
        ? `全局剩余雷数推导：结合全局雷数限制，确定 ${coord} 必为地雷。`
        : `全局剩余雷数推导：结合全局雷数限制，确定 ${coord} 为 100% 安全格。`;
    case "probability_guess":
      return `当前无 100% 确定安全格 — 精确组合概率推理选择最低风险格 ${coord}（触雷概率 ${pct}）。`;
    case "minimal_rule":
      return move.action === "flag"
        ? `Minimal 0/1 规则：数字 1 周围仅剩唯一未翻格，对 ${coord} 插旗。`
        : `Minimal 0/1 规则：数字 0/1 周围条件满足，安全翻开 ${coord}。`;
    case "conflict_fallback":
      return `检测到手动插旗与数字约束冲突 — 估测最安全位置为 ${coord}（估计风险 ${pct || "50.0%"}）。`;
    case "no_moves":
      return move.reason.includes("already over")
        ? "当前对局已结束。"
        : "Minimal AI 已卡住：无法处理大于 1 的数字约束或概率推理。";
    default:
      return move.reason;
  }
}
