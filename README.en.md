<div align="center">

# 💣 Minesweeper AI Studio

**Multi-Stage CSP Propagation · Connected-Component Exact Backtracking · Global Combinatorial Probability · Bilingual Web UI**

[![简体中文](https://img.shields.io/badge/语言-简体中文-475569?style=for-the-badge)](./README.md)
[![English](https://img.shields.io/badge/Language-English-0ea5e9?style=for-the-badge)](./README.en.md)

<br />

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat-square&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688?style=flat-square&logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-18-61DAFB?style=flat-square&logo=react&logoColor=0b0f17)
![TypeScript](https://img.shields.io/badge/TypeScript-5.7-3178C6?style=flat-square&logo=typescript&logoColor=white)
![Vite](https://img.shields.io/badge/Vite-6-646CFF?style=flat-square&logo=vite&logoColor=white)
![Tests](https://img.shields.io/badge/Pytest-11%20Passed-10b981?style=flat-square&logo=pytest&logoColor=white)

<br />

<img src="./docs/screenshots/studio-en.png" alt="Minesweeper AI Studio Preview" width="100%" />

<sub>Intermediate 16×16 live workbench: exact mine-risk probability heatmap (0%–100%), recommended next-move highlight, and explainable AI telemetry</sub>

</div>

---

## ✨ Highlights

| Area | Capabilities |
| :--- | :--- |
| 🧠 **4-Stage Exact CSP Solver (`v2`)** | Constraint Propagation → Pairwise Subset Elimination → Connected-Component Backtracking → Global Combinatorial DP |
| 🔥 **Live Mine-Risk Heatmap** | Overlays exact `0%`–`100%` marginal mine probabilities directly onto hidden cells with green-to-red risk gradients |
| 🔍 **Explainable AI Telemetry** | Real-time strategy badges, natural-language move explanations, frontier/component metrics, and millisecond latency logs |
| ⚔️ **v1 vs v2 Same-Seed Benchmark** | Preserves the original `Minimal AI (v1)` baseline for head-to-head comparison via UI modal or CLI on identical board seeds |
| 🌐 **Bilingual Studio (ZH / EN)** | Instant Chinese/English toggle, manual play + chord reveal + trackpad flag mode, custom boards, and keyboard shortcuts |

---

## 🧩 Architecture & CSP Solver Pipeline

```mermaid
flowchart LR
    UI["React + TypeScript (Vite)<br/>Board · Heatmap · Telemetry"] <-->|"REST API (/api/*)"| API["FastAPI Backend"]
    API --> Engine["MinesweeperGame Engine<br/>Safe First Zone · Chord · Seeded RNG"]
    API --> S1["Stage 1: Constraint Propagation<br/>O(N) Certain Safe / Mine Deduction"]
    S1 --> S2["Stage 2: Subset Elimination<br/>Instant 1-2-1 / 1-2-2-1 Reduction"]
    S2 --> S3["Stage 3: Component Backtracking<br/>Cut-Width Ordering + Forward Checking"]
    S3 --> S4["Stage 4: Global Combinatorial DP<br/>Remaining Mines & Interior Weighting"]
    S4 --> Decision["Recommended Move + Exact Heatmap"]
```

> [!TIP]
> **Why Exact CSP + Combinatorial Probability Excels at Minesweeper**
> When deterministic propagation stalls, the solver decomposes the frontier into independent connected components and combines their mine-count distributions with the remaining global mines $M_{\text{rem}}$ and unconstrained interior cells $N_{\text{int}}$ weighted by $\binom{N_{\text{int}}}{M_{\text{rem}} - m}$, yielding exact marginal probabilities $P(\text{mine} \mid \text{board})$ in milliseconds.

---

## 📊 Benchmark Results

Head-to-head comparison of **Minimal AI (v1)** vs **CSP Probability AI (v2)** on identical seeds (`make benchmark`, 50 games per difficulty, `seed=1000`):

| Difficulty | Board / Mines | Minimal AI (v1) | CSP Probability AI (v2) | Win Rate Gain | CSP Avg Time / Game |
| :--- | :---: | :---: | :---: | :---: | :---: |
| 🟢 **5×5 Starter** | 5×5 · 1 mine | 100.0% (50/50) | **100.0% (50/50)** | — | `0.04 ms` |
| 🔵 **Beginner** | 8×8 · 10 mines | 4.0% (2/50) | **96.0% (48/50)** | **+92.0%** | `2.10 ms` |
| 🟠 **Intermediate** | 16×16 · 40 mines | 0.0% (0/50) | **80.0% (40/50)** | **+80.0%** | `40.24 ms` |
| 🔴 **Expert** | 16×30 · 99 mines | 0.0% (0/50) | **34.0% (17/50)** | **+34.0%** | `227.44 ms` |

---

## 🚀 Quick Start

### Prerequisites
- **Python 3.10+**
- **Node.js 18+** & `npm`

### Setup & Run Locally
```bash
# 1. Clone the repository
git clone https://github.com/WILLYYDS/Minesweeper-AI-Project.git
cd Minesweeper-AI-Project

# 2. Install backend virtualenv and frontend packages
make setup

# 3. Start FastAPI backend + Vite frontend dev server
make dev
```

Open in your browser:
- **Frontend Studio**: `http://127.0.0.1:5173`
- **Backend OpenAPI Docs**: `http://127.0.0.1:8000/docs`

### Useful Commands
```bash
make test       # Run pytest unit & API tests (11 tests)
make benchmark  # Run CLI Minimal AI vs CSP AI benchmark
make build      # Type-check and build production frontend bundle
```

---

## ⌨️ Controls & Keyboard Shortcuts

| Input / Shortcut | Action |
| :---: | :--- |
| `Left-click` / `Right-click` | Reveal cell / toggle flag (or switch to Click-to-Flag mode for trackpads) |
| `Click Revealed Number` | Chord-reveal all unflagged neighbors when adjacent flags match |
| `Space` | Execute 1 AI step |
| `P` | Toggle Auto-Solve |
| `H` | Toggle Probability Heatmap |
| `R` | Start a new game |

---

<details>
<summary><b>📁 Project Structure</b></summary>

```text
Minesweeper-AI/
├── Makefile                    # One-command setup, dev, test, benchmark, build
├── README.md                   # Chinese README (Primary)
├── README.en.md                # English README
├── docs/
│   └── screenshots/            # Live Chinese & English UI screenshots
├── backend/
│   ├── pyproject.toml
│   ├── requirements.txt
│   ├── minesweeper/
│   │   ├── game.py             # Core Minesweeper engine
│   │   ├── api.py              # FastAPI REST API
│   │   ├── benchmark.py        # CLI & programmatic benchmark runner
│   │   └── solvers/
│   │       ├── base.py         # Solver interface & structured AnalysisResult
│   │       ├── minimal.py      # Minimal AI (v1 baseline)
│   │       └── csp.py          # 4-stage CSP Exact Probability Solver (v2)
│   └── tests/
│       ├── test_game.py
│       ├── test_solvers.py
│       └── test_api.py
└── frontend/
    ├── package.json
    ├── vite.config.ts
    └── src/
        ├── App.tsx
        ├── i18n.ts             # Chinese-first ZH/EN dictionary
        ├── api/client.ts
        ├── types/game.ts
        └── components/
            ├── Board.tsx
            ├── ControlPanel.tsx
            ├── AnalyticsPanel.tsx
            └── BenchmarkModal.tsx
```

</details>

<details>
<summary><b>🔌 REST API Endpoints</b></summary>

| Method | Endpoint | Description |
| :---: | :--- | :--- |
| `GET` | `/api/health` | Health check with available difficulty presets and solvers |
| `POST` | `/api/games` | Create a new game (preset, custom dimensions, optional seed) |
| `POST` | `/api/games/{id}/reveal` | Reveal a cell and return updated board + AI analysis |
| `POST` | `/api/games/{id}/flag` | Toggle a flag and return updated analysis |
| `POST` | `/api/games/{id}/chord` | Chord-reveal neighbors of a satisfied numbered cell |
| `POST` | `/api/games/{id}/analyze` | Compute AI recommendation and probability heatmap without mutating state |
| `POST` | `/api/games/{id}/ai-step` | Execute 1–50 AI steps and return executed decision traces |
| `POST` | `/api/benchmark` | Compare Minimal AI vs CSP AI on identical board seeds |

</details>

---

## 🗺️ Roadmap

- [x] Clean full-stack `backend/` + `frontend/` repository architecture
- [x] 4-stage CSP + connected-component exact probability solver & live heatmap
- [x] Bilingual Chinese/English UI and documentation
- [ ] Add a **Deep RL (PyTorch CNN / DQN)** solver to benchmark neural approaches against exact CSP
- [ ] Add an **LLM Agent** mode to visualize step-by-step reasoning vs symbolic algorithms
- [ ] Add Docker Compose one-command deployment

---

<div align="center">

**Author**: **Jiayun Wang** ([@WILLYYDS](https://github.com/WILLYYDS))

If you find this project useful, feel free to leave a ⭐ Star!

</div>
