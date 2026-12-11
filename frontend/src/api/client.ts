import type {
  AnalysisData,
  BenchmarkResponse,
  GameResponse,
  PresetKey,
  SolverKey,
} from "../types/game";

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(path, {
    headers: {
      "Content-Type": "application/json",
    },
    ...options,
  });

  if (!res.ok) {
    let message = `Request failed (${res.status})`;
    try {
      const err = await res.json();
      if (err?.detail) {
        message = typeof err.detail === "string" ? err.detail : JSON.stringify(err.detail);
      }
    } catch {
      // ignore non-json error body
    }
    throw new Error(message);
  }
  return (await res.json()) as T;
}

export const api = {
  createGame(params: {
    preset?: PresetKey;
    rows?: number;
    cols?: number;
    mines?: number;
    seed?: number;
    solver: SolverKey;
    includeHeatmap: boolean;
  }): Promise<GameResponse> {
    return request<GameResponse>("/api/games", {
      method: "POST",
      body: JSON.stringify(params),
    });
  },

  reveal(
    gameId: string,
    row: number,
    col: number,
    solver: SolverKey,
    includeHeatmap: boolean
  ): Promise<GameResponse> {
    return request<GameResponse>(`/api/games/${gameId}/reveal`, {
      method: "POST",
      body: JSON.stringify({ row, col, solver, includeHeatmap }),
    });
  },

  toggleFlag(
    gameId: string,
    row: number,
    col: number,
    solver: SolverKey,
    includeHeatmap: boolean
  ): Promise<GameResponse> {
    return request<GameResponse>(`/api/games/${gameId}/flag`, {
      method: "POST",
      body: JSON.stringify({ row, col, solver, includeHeatmap }),
    });
  },

  chord(
    gameId: string,
    row: number,
    col: number,
    solver: SolverKey,
    includeHeatmap: boolean
  ): Promise<GameResponse> {
    return request<GameResponse>(`/api/games/${gameId}/chord`, {
      method: "POST",
      body: JSON.stringify({ row, col, solver, includeHeatmap }),
    });
  },

  analyze(
    gameId: string,
    solver: SolverKey,
    includeHeatmap: boolean
  ): Promise<{ gameId: string; analysis: AnalysisData }> {
    return request<{ gameId: string; analysis: AnalysisData }>(`/api/games/${gameId}/analyze`, {
      method: "POST",
      body: JSON.stringify({ solver, includeHeatmap }),
    });
  },

  aiStep(
    gameId: string,
    solver: SolverKey,
    steps: number,
    includeHeatmap: boolean
  ): Promise<GameResponse> {
    return request<GameResponse>(`/api/games/${gameId}/ai-step`, {
      method: "POST",
      body: JSON.stringify({ solver, steps, includeHeatmap }),
    });
  },

  runBenchmark(params: {
    preset: PresetKey;
    games: number;
    seed: number;
  }): Promise<BenchmarkResponse> {
    return request<BenchmarkResponse>("/api/benchmark", {
      method: "POST",
      body: JSON.stringify(params),
    });
  },
};
