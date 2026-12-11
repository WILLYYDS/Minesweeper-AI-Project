export type GameStatus = "ready" | "playing" | "won" | "lost";
export type SolverKey = "csp" | "minimal";
export type PresetKey = "easy" | "beginner" | "intermediate" | "expert";

export interface CellData {
  row: number;
  col: number;
  state: "hidden" | "revealed" | "flagged";
  value: number | null;
  isMine: boolean;
  isExploded: boolean;
  isWrongFlag: boolean;
}

export interface GameState {
  rows: number;
  cols: number;
  totalMines: number;
  flagsPlaced: number;
  remainingMines: number;
  revealedCount: number;
  safeTotal: number;
  progress: number;
  status: GameStatus;
  moves: number;
  seed: number;
  elapsedSeconds: number;
  lastAction: {
    type: string;
    row: number;
    col: number;
  } | null;
  board: CellData[][];
}

export interface RecommendedMove {
  action: "reveal" | "flag" | "leave";
  row: number | null;
  col: number | null;
  reason: string;
  strategy: string;
  confidence: number;
  mineProbability: number | null;
}

export interface ExecutedMove extends RecommendedMove {
  elapsedMs: number;
}

export interface AnalysisData {
  recommendedMove: RecommendedMove;
  safeCells: Array<{ row: number; col: number }>;
  mineCells: Array<{ row: number; col: number }>;
  probabilities: Record<string, number>;
  frontierSize: number;
  componentCount: number;
  exactComponents: number;
  elapsedMs: number;
  conflictDetected: boolean;
}

export interface GameResponse {
  gameId: string;
  game: GameState;
  analysis: AnalysisData;
  executedMoves?: ExecutedMove[];
}

export interface PresetInfo {
  key: PresetKey;
  label: string;
  rows: number;
  cols: number;
  mines: number;
}

export interface BenchmarkSolverResult {
  solver: SolverKey;
  preset: PresetKey;
  games: number;
  wins: number;
  losses: number;
  stalled: number;
  winRate: number;
  avgMoves: number;
  avgTimeMs: number;
  totalTimeMs: number;
  strategyCounts: Record<string, number>;
}

export interface BenchmarkResponse {
  preset: PresetInfo;
  games: number;
  seed: number;
  results: BenchmarkSolverResult[];
}
