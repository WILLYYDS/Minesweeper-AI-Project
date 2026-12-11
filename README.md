# 扫雷 AI 实验台（Minesweeper AI Studio）

[简体中文](./README.md) | [English](./README.en.md)

一个前后端分离的**交互式扫雷 AI 工作台**：后端基于 Python 实现**多阶段 CSP 约束传播 + 连通分量精确回溯 + 全局组合概率推理**求解器（并保留原版 `Minimal AI` 基线用于对比），前端使用 **React + TypeScript (Vite)** 提供实时触雷概率热力图、AI 决策解释面板与同种子对比基准测试。

---

## 核心特性

- **多阶段 CSP 精确概率求解器（`v2`）**：
  1. **单格约束传播**：$O(N)$ 不动点推导，秒解所有基础确定安全格与确定地雷。
  2. **成对广义子集消元**：通过对重叠约束集合做差，微秒级自动破解 `1-2-1`、`1-2-2-1` 等耦合模式，无需进入搜索。
  3. **连通分量拆分 + 前向检验回溯**：将边界未知格拆分为独立连通分量，按最小割宽/度优先排序变量，并在回溯中增量剪枝。
  4. **全局雷数与内部格组合耦合**：通过动态规划合并各连通分量的雷数分布，并结合二项式权重 $\binom{N_{\text{内}}}{M_{\text{余}} - m}$ 计算每个格子的精确边际触雷概率 $P(\text{雷} \mid \text{棋盘})$。
- **现代化双语交互界面（默认中文，支持一键切换中 / 英）**：
  - 支持手动游玩（左键翻开、右键插旗、点击数字自动展开、触控板左键插旗切换）与随时接管给 AI。
  - **实时概率热力图**：在未翻开格子上直接显示 `0%`～`100%` 精确触雷概率，并高亮 AI 推荐的下一步。
  - **AI 推理与状态面板**：实时展示策略标签（约束传播 / 子集消元 / 精确回溯 / 全局雷数推导 / 概率决策）、中文/英文决策解释、边界分量统计、单步推理耗时与决策轨迹。
  - **同种子重玩 & 基准对比弹窗**：在完全相同的随机棋盘上直观对比 `Minimal AI (v1)` 与 `CSP 概率 AI (v2)` 的胜率与耗时。

---

## 基准测试成绩（每难度 50 局，相同随机种子）

使用 `make benchmark`（`--games 50 --seed 1000`）实测结果：

| 难度 | 棋盘规格 / 雷数 | Minimal AI (v1) 胜率 | CSP 概率 AI (v2) 胜率 | CSP 单局平均耗时 |
| :--- | :---: | :---: | :---: | :---: |
| **5×5 入门** | 5×5 · 1 雷 | 100.0% (50/50) | **100.0% (50/50)** | 0.04 ms |
| **初级 (Beginner)** | 8×8 · 10 雷 | 4.0% (2/50) | **96.0% (48/50)** | 2.10 ms |
| **中级 (Intermediate)** | 16×16 · 40 雷 | 0.0% (0/50) | **80.0% (40/50)** | 40.24 ms |
| **高级 (Expert)** | 16×30 · 99 雷 | 0.0% (0/50) | **34.0% (17/50)** | 227.44 ms |

---

## 仓库目录结构

```text
Minesweeper-AI/
├── Makefile                    # 一键安装、启动、测试、基准评测与构建
├── README.md                   # 中文主文档
├── README.en.md                # English Documentation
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

---

## 本地快速启动

### 环境要求
- **Python 3.10+**
- **Node.js 18+** 与 `npm`

### 1. 安装依赖
```bash
make setup
```

### 2. 启动前后端开发服务
```bash
make dev
```
- 前端页面：`http://127.0.0.1:5173`
- 后端 API 文档：`http://127.0.0.1:8000/docs`

### 3. 运行测试与基准对比
```bash
# 运行后端单元测试与 API 测试
make test

# 运行命令行基准测试（Minimal AI vs CSP AI）
make benchmark

# 构建前端生产包
make build
```

---

## 网页端快捷键

| 按键 | 功能 |
| :---: | :--- |
| `Space` | 执行 1 步 AI 决策 |
| `P` | 开启 / 暂停 AI 自动求解 |
| `H` | 开启 / 关闭概率热力图 |
| `R` | 新开一局 |

---

## 作者
- **Jiayun Wang** ([@WILLYYDS](https://github.com/WILLYYDS))
