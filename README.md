<div align="center">

# 💣 扫雷 AI 实验台 · Minesweeper AI Studio

**多阶段 CSP 约束传播 · 连通分量精确回溯 · 全局组合概率推理 · 交互式双语 Web 工作台**

[![简体中文](https://img.shields.io/badge/语言-简体中文-0ea5e9?style=for-the-badge)](./README.md)
[![English](https://img.shields.io/badge/Language-English-475569?style=for-the-badge)](./README.en.md)

<br />

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=flat-square&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688?style=flat-square&logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-18-61DAFB?style=flat-square&logo=react&logoColor=0b0f17)
![TypeScript](https://img.shields.io/badge/TypeScript-5.7-3178C6?style=flat-square&logo=typescript&logoColor=white)
![Vite](https://img.shields.io/badge/Vite-6-646CFF?style=flat-square&logo=vite&logoColor=white)
![Tests](https://img.shields.io/badge/Pytest-11%20Passed-10b981?style=flat-square&logo=pytest&logoColor=white)

<br />

<img src="./docs/screenshots/studio-zh.png" alt="扫雷 AI 实验台中文界面预览" width="100%" />

<sub>中级 16×16 棋盘实机演示：实时精确触雷概率热力图（0%～100%）、推荐落子高亮与可解释 AI 推理面板</sub>

</div>

---

## ✨ 项目亮点

| 维度 | 核心能力 |
| :--- | :--- |
| 🧠 **四阶段 CSP 精确求解器 (`v2`)** | 单格约束传播 → 成对广义子集消元 → 连通分量前向检验回溯 → 全局剩余雷数组合 DP 精确概率 |
| 🔥 **实时触雷概率热力图** | 在每个未知格直接叠加 `0%`–`100%` 精确边际触雷概率，绿→黄→红直观呈现风险分布 |
| 🔍 **可解释 AI 推理遥测** | 每一步实时展示策略来源（约束传播 / 子集消元 / 精确回溯 / 全局雷数推导 / 概率决策）、自然语言解释与毫秒级耗时 |
| ⚔️ **v1 vs v2 同种子基准对比** | 保留原版 `Minimal AI (v1)` 0/1 规则基线，支持网页弹窗与 CLI 同随机种子直接 PK 胜率与速度 |
| 🌐 **中英双语 & 丝滑交互** | 默认中文、右上角一键切换中/英；支持左键翻开、右键插旗、点击数字自动展开、触控板插旗模式与快捷键控制 |

---

## 🧩 系统架构与 CSP 求解流水线

```mermaid
flowchart LR
    UI["React + TypeScript (Vite)<br/>棋盘 · 概率热力图 · 推理面板"] <-->|"REST API (/api/*)"| API["FastAPI 后端服务"]
    API --> Engine["MinesweeperGame 核心引擎<br/>首步安全区 · 自动展开 · 种子复现"]
    API --> S1["Stage 1: 单格约束传播<br/>O(N) 确定安全 / 确定地雷"]
    S1 --> S2["Stage 2: 成对子集消元<br/>微秒破解 1-2-1 / 1-2-2-1"]
    S2 --> S3["Stage 3: 连通分量精确回溯<br/>割宽排序 + 增量前向剪枝"]
    S3 --> S4["Stage 4: 全局组合概率 DP<br/>结合剩余雷数与内部格二项权重"]
    S4 --> Decision["输出最优决策与全盘精确热力图"]
```

> [!TIP]
> **为什么扫雷里经典 CSP + 组合概率如此强大？**
> 扫雷是一个规则完全确定的不完全信息推理问题。当局部确定推导耗尽时，求解器把边界未知格按约束连通性拆分，结合全局剩余雷数 $M_{\text{余}}$ 与非边界内部格数量 $N_{\text{内}}$，以二项式权重 $\binom{N_{\text{内}}}{M_{\text{余}} - m}$ 精确计算每个格子的边际触雷概率 $P(\text{雷} \mid \text{棋盘})$，在纯 Python 下仍能保持毫秒级单步响应。

---

## 📊 基准评测成绩

在完全相同的随机种子集合上对比原版 **Minimal AI (v1)** 与升级版 **CSP 概率 AI (v2)**（`make benchmark`，每难度 50 局，`seed=1000`）：

| 难度 | 棋盘规格 / 雷数 | Minimal AI (v1) | CSP 概率 AI (v2) | 胜率提升 | CSP 单局平均耗时 |
| :--- | :---: | :---: | :---: | :---: | :---: |
| 🟢 **5×5 入门** | 5×5 · 1 雷 | 100.0% (50/50) | **100.0% (50/50)** | — | `0.04 ms` |
| 🔵 **初级 (Beginner)** | 8×8 · 10 雷 | 4.0% (2/50) | **96.0% (48/50)** | **+92.0%** | `2.10 ms` |
| 🟠 **中级 (Intermediate)** | 16×16 · 40 雷 | 0.0% (0/50) | **80.0% (40/50)** | **+80.0%** | `40.24 ms` |
| 🔴 **高级 (Expert)** | 16×30 · 99 雷 | 0.0% (0/50) | **34.0% (17/50)** | **+34.0%** | `227.44 ms` |

---

## 🚀 本地快速启动

### 环境要求
- **Python 3.10+**
- **Node.js 18+** 与 `npm`

### 一键安装与启动
```bash
# 1. 克隆项目
git clone https://github.com/WILLYYDS/Minesweeper-AI-Project.git
cd Minesweeper-AI-Project

# 2. 一键创建 Python 虚拟环境并安装前后端依赖
make setup

# 3. 同时启动 FastAPI 后端与 Vite 前端开发服务
make dev
```

启动后访问：
- **前端实验台**：`http://127.0.0.1:5173`
- **后端 OpenAPI 文档**：`http://127.0.0.1:8000/docs`

### 常用开发命令
```bash
make test       # 运行 pytest 单元测试与 FastAPI 接口测试（11 项）
make benchmark  # 命令行运行 Minimal AI vs CSP AI 全难度基准对比
make build      # TypeScript 类型检查并构建前端生产包
```

---

## ⌨️ 网页端交互与快捷键

| 操作 / 快捷键 | 说明 |
| :---: | :--- |
| `左键点击` / `右键点击` | 翻开格子 / 插旗标记（顶栏可切换「左键：插旗」方便触控板） |
| `点击已翻开数字` | 周围旗数等于数字时，自动展开周围全部未翻开格（Chord） |
| `Space` | 执行 1 步 AI 决策 |
| `P` | 开启 / 暂停 AI 自动求解 |
| `H` | 开启 / 关闭实时概率热力图 |
| `R` | 随机新开一局 |

---

<details>
<summary><b>📁 查看完整仓库目录结构</b></summary>

```text
Minesweeper-AI/
├── Makefile                    # 一键安装、启动、测试、基准评测与构建
├── README.md                   # 中文主文档
├── README.en.md                # English Documentation
├── docs/
│   └── screenshots/            # 中/英文实机界面高清截图
├── backend/
│   ├── pyproject.toml
│   ├── requirements.txt
│   ├── minesweeper/
│   │   ├── game.py             # 扫雷核心引擎（预设难度、首步安全区、自动展开）
│   │   ├── api.py              # FastAPI REST 接口服务
│   │   ├── benchmark.py        # 命令行与接口基准评测模块
│   │   └── solvers/
│   │       ├── base.py         # 求解器抽象基类与结构化推理输出
│   │       ├── minimal.py      # Minimal AI（v1 0/1 规则基线）
│   │       └── csp.py          # CSP 约束传播 + 连通分量精确概率求解器（v2）
│   └── tests/
│       ├── test_game.py
│       ├── test_solvers.py
│       └── test_api.py
└── frontend/
    ├── package.json
    ├── vite.config.ts
    └── src/
        ├── App.tsx
        ├── i18n.ts             # 默认中文 + 中/英双语词典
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
<summary><b>🔌 查看后端 REST API 接口一览</b></summary>

| Method | Endpoint | 说明 |
| :---: | :--- | :--- |
| `GET` | `/api/health` | 健康检查，返回所有难度预设与求解器元信息 |
| `POST` | `/api/games` | 创建新对局（支持预设难度、自定义行列雷数与指定种子） |
| `POST` | `/api/games/{id}/reveal` | 翻开指定格子并返回最新棋盘与 AI 热力图分析 |
| `POST` | `/api/games/{id}/flag` | 切换插旗状态并返回最新分析 |
| `POST` | `/api/games/{id}/chord` | 数字格快速展开 |
| `POST` | `/api/games/{id}/analyze` | 仅做 AI 推理分析与概率热力图计算（不修改棋盘） |
| `POST` | `/api/games/{id}/ai-step` | 执行 1～50 步 AI 自动决策并返回逐步推理日志 |
| `POST` | `/api/benchmark` | 同种子批量对比 Minimal AI 与 CSP AI 胜率与耗时 |

</details>

---

## 🗺️ 后续迭代计划（Roadmap）

- [x] 重构为清晰的 `backend/` + `frontend/` 前后端分离工程结构
- [x] 实现四阶段 CSP + 连通分量精确概率求解器与热力图可视化
- [x] 默认中文 + 中/英双语界面与双语文档
- [ ] 新增 **深度强化学习（PyTorch CNN / DQN）** 求解器，与经典 CSP 求解器同台对比
- [ ] 新增 **LLM Agent 扫雷模式**，可视化展示大模型推理链路与传统算法差异
- [ ] 增加 Docker Compose 一键部署与纯前端静态演示模式

---

<div align="center">

**作者**：**Jiayun Wang** ([@WILLYYDS](https://github.com/WILLYYDS))

如果这个项目对你有帮助，欢迎点一颗 ⭐ Star！

</div>
