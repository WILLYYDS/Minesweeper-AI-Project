# Minesweeper AI Studio

[简体中文](./README.md) | [English](./README.en.md)

An interactive **Minesweeper AI Workbench** featuring a Python **Constraint Satisfaction + Connected-Component Exact Probability Solver**, a **Minimal AI (v1)** baseline for side-by-side comparison, a **FastAPI** backend, and a bilingual (**Chinese / English**) **React + TypeScript (Vite)** web UI with live mine-risk heatmaps and explainable move telemetry.

---

## Highlights

- **Multi-Stage CSP Exact Probability Solver (`v2`)**:
  1. **Single-Cell Constraint Propagation** — fast $O(N)$ fixed-point deduction of trivially safe and certain-mine neighbors.
  2. **Pairwise Generalized Subset Elimination** — resolves coupled constraints (such as `1-2-1`, `1-2-2-1`, and overlapping frontier differences) in microseconds without search.
  3. **Connected-Component Decomposition + Forward-Checking Backtracking** — splits the frontier into independent components, orders variables by cut-width/degree, and enumerates valid assignments with incremental pruning.
  4. **Global Combinatorial Probability Inference** — couples component mine distributions with remaining global mines and interior cells via dynamic programming and binomial weighting $\binom{N_{\text{int}}}{M_{\text{rem}} - m}$ to compute exact marginal mine probabilities $P(\text{mine} \mid \text{board})$.
- **Interactive Bilingual Web Studio (Chinese Default + Instant EN Toggle)**:
  - Play manually (left-click reveal, right-click flag, click revealed number to chord, trackpad flag-mode toggle) or hand over to AI at any step.
  - **Live Probability Heatmap** showing exact `0%`–`100%` mine risk directly on hidden cells plus recommended-move highlights.
  - **AI Reasoning & Telemetry Panel** displaying strategy badges, natural-language move explanations, frontier/component counts, inference latency, and decision history.
  - **Same-Seed Replay & Head-to-Head Benchmark Modal** to compare `Minimal AI (v1)` vs `CSP Probability AI (v2)` on identical boards.

---

## Benchmark Results (50 Games per Difficulty, Identical Seeds)

Measured with `make benchmark` (`--games 50 --seed 1000`):

| Difficulty | Board / Mines | Minimal AI (v1) Win Rate | CSP Probability AI (v2) Win Rate | CSP Avg Time / Game |
| :--- | :---: | :---: | :---: | :---: |
| **5×5 Starter** | 5×5 · 1 mine | 100.0% (50/50) | **100.0% (50/50)** | 0.04 ms |
| **Beginner** | 8×8 · 10 mines | 4.0% (2/50) | **96.0% (48/50)** | 2.10 ms |
| **Intermediate** | 16×16 · 40 mines | 0.0% (0/50) | **80.0% (40/50)** | 40.24 ms |
| **Expert** | 16×30 · 99 mines | 0.0% (0/50) | **34.0% (17/50)** | 227.44 ms |

---

## Project Structure

```text
Minesweeper-AI/
├── Makefile                    # One-command setup, dev, test, benchmark, build
├── README.md                   # Chinese README (Primary)
├── README.en.md                # English README
├── backend/
│   ├── pyproject.toml
│   ├── requirements.txt
│   ├── minesweeper/
│   │   ├── game.py             # Minesweeper engine (presets, lazy safe first click, chord)
│   │   ├── api.py              # FastAPI REST API
│   │   ├── benchmark.py        # CLI & programmatic benchmark runner
│   │   └── solvers/
│   │       ├── base.py         # Solver interface & structured AnalysisResult
│   │       ├── minimal.py      # Minimal AI (v1 baseline)
│   │       └── csp.py          # CSP + Connected-Component Exact Probability Solver (v2)
│   └── tests/
│       ├── test_game.py
│       ├── test_solvers.py
│       └── test_api.py
└── frontend/
    ├── package.json
    ├── vite.config.ts
    └── src/
        ├── App.tsx
        ├── i18n.ts             # Chinese-first ZH/EN translations
        ├── api/client.ts
        ├── types/game.ts
        └── components/
            ├── Board.tsx
            ├── ControlPanel.tsx
            ├── AnalyticsPanel.tsx
            └── BenchmarkModal.tsx
```

---

## Quick Start

### Prerequisites
- **Python 3.10+**
- **Node.js 18+** & `npm`

### 1. Install Dependencies
```bash
make setup
```

### 2. Run Locally (Backend + Frontend)
```bash
make dev
```
- Frontend UI: `http://127.0.0.1:5173`
- Backend API & OpenAPI Docs: `http://127.0.0.1:8000/docs`

### 3. Run Tests & Benchmarks
```bash
# Run pytest suite
make test

# Run CLI benchmark comparing Minimal AI vs CSP AI
make benchmark

# Build production frontend bundle
make build
```

---

## Keyboard Shortcuts (Web UI)

| Key | Action |
| :---: | :--- |
| `Space` | Execute 1 AI step |
| `P` | Toggle Auto-Solve |
| `H` | Toggle Probability Heatmap |
| `R` | Start a new game |

---

## Author
- **Jiayun Wang** ([@WILLYYDS](https://github.com/WILLYYDS))
