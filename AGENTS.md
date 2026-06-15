# AGENTS.md — 电商用户行为实时分析系统

基于 Flume+Kafka+Flink(PyFlink) 的电商用户行为实时分析与可视化系统。
Python 替代原 Scala 实现，完成全部基础+扩展指标，目标评优。

## 项目目录

```
course-design/
├── AGENTS.md                   # 本文件 — 项目总览 + 核心约束
├── guide.md                    # 开发指南 — 命令速查 + 调试 + 容器
├── .gitignore
├── .env.example                # 环境变量模板
├── docker-compose.yaml         # Kafka + PostgreSQL（本地参考，不实际运行）
│
├── docs/                       # 架构与规范文档
│   ├── AGENTS.md               # 文档阅读规则（AI 进入 docs/ 时必读）
│   ├── log.md                  # 变更日志（每次代码更新后维护）
│   ├── tasks.md                # 主任务文档（40 任务，含验收标准）
│   ├── architecture.md         # 系统架构 + 数据流
│   ├── tech-stack.md           # 技术栈选型 + 依赖铁律（引入新依赖前必读）
│   ├── api-spec.md             # 后端 API 接口规范
│   ├── report.md               # 实践报告
│   ├── defense.md              # 答辩演示脚本
│   └── (原有任务书+guide — 只读参考，勿修改)
│
├── log_generator/              # ① 日志生成（Python）
│   ├── AGENTS.md
│   ├── generator.py            # 核心生成逻辑
│   ├── fields.py               # 字段定义 + 随机策略
│   └── scheduler.py            # 定时任务调度
│
├── pipeline/                   # ② PyFlink 流处理
│   ├── AGENTS.md
│   ├── utils.py                # 纯 Python 工具函数（可独立测试）
│   ├── main.py                 # Flink Job 入口（基础+扩展全部14项指标）
│   ├── source.py               # Kafka Source Connector
│   ├── processors/             # 指标计算算子
│   │   ├── visit_count.py      # 基础：每日访问量 B1
│   │   ├── sale_volume.py      # 基础：每日销售额 B2
│   │   ├── store_sale.py       # 基础：每门店销售额 B3
│   │   ├── goods_ranking.py    # 基础：商品销量 Top10 B4
│   │   └── extensions.py       # 扩展：全部10项扩展指标 E1-E10
│   └── sinks/
│       └── postgres_sink.py    # PostgreSQL 结果写入（通用）
│
├── backend/                    # ③ FastAPI 后端
│   ├── AGENTS.md
│   ├── main.py                 # FastAPI app 入口（含全局异常处理）
│   ├── config.py               # 配置管理 (pydantic-settings)
│   ├── database.py             # DB 连接 (SQLite dev / PG prod)
│   ├── models.py               # SQLAlchemy ORM 模型（10 表）
│   ├── schemas.py              # Pydantic 响应模型
│   └── routers/
│       ├── metrics.py          # 指标查询 REST API（12 端点）
│       ├── realtime.py         # 实时推送 SSE
│       └── demo.py             # Demo 数据生成（30 天模拟数据）
│
├── frontend/                   # ④ Next.js 可视化
│   ├── AGENTS.md
│   ├── package.json
│   ├── next.config.mjs
│   ├── tailwind.config.ts
│   ├── tsconfig.json
│   ├── postcss.config.js
│   ├── app/                    # App Router（Sidebar + 5 页面）
│   │   ├── layout.tsx          # 根布局（Sidebar + SSE + 30s 轮询）
│   │   ├── page.tsx            # / 总览
│   │   ├── traffic/page.tsx    # /traffic 流量分析
│   │   ├── sales/page.tsx      # /sales 销售分析
│   │   ├── goods/page.tsx      # /goods 商品排行
│   │   └── stores/page.tsx     # /stores 门店排行
│   ├── components/             # 图表组件
│   │   ├── Sidebar.tsx         # 侧边栏导航
│   │   ├── Dashboard.tsx       # 仪表盘容器（保留）
│   │   ├── MetricsCard.tsx     # KPI 指标卡片
│   │   ├── LineChart.tsx       # ECharts 折线图
│   │   ├── BarChart.tsx        # ECharts 柱状图
│   │   ├── PieChart.tsx        # ECharts 饼图
│   │   ├── RankingTable.tsx    # 排行榜表格
│   │   └── ErrorBoundary.tsx   # React 错误边界
│   ├── stores/                 # Zustand 状态管理
│   │   └── dashboardStore.ts   # 仪表盘全局状态
│   └── lib/
│       └── api.ts              # fetchMetrics + connectSSE
│
├── tests/                      # 测试集
│   ├── AGENTS.md               # 测试规则 — pytest
│   ├── test_log_generator/     # 日志生成测试 (27 tests)
│   ├── test_pipeline/          # 流处理测试 (60 tests)
│   └── test_backend/           # 后端 API 测试 (7 tests)
│
└── scripts/                    # 工具脚本
    ├── init_db.sql             # PostgreSQL 建表语句（10 表 + 索引）
    ├── start_all.sh            # 一键启动脚本
    ├── flume-spool-memory-kafka.conf  # Flume 采集配置
    └── kafka_producer.py       # 本地 Kafka 生产者（模拟 Flume）
```

## 流水线概览

```
data.py  ──→  Flume  ──→  Kafka  ──→  PyFlink  ──→  PostgreSQL  ──→  FastAPI  ──→  Next.js
(日志生成)   (采集)     (缓存)      (流计算)       (存储)          (API)       (可视化)
```

日志字段（11个，逗号分隔）：
```
rowkey, username, age, sex, goods_no, goods_price, store_id, behavior_type, phone, email, date
```
行为类型：pv(浏览) / buy(购买) / cart(加购) / fav(收藏) / scan(扫码)

## 指标清单

### 基础指标（4项 — 必须）
| # | 指标 | MySQL表 | 说明 |
|---|------|---------|------|
| B1 | 每日访问量 | visitcount_everyday | 所有行为类型计数 |
| B2 | 每日销售额 | salevolume | buy行为的 goods_price 求和 |
| B3 | 每门店销售额 | store_sale | 按 (日期, 门店) 聚合 |
| B4 | 商品销量Top10 | goods_top10 | 按购买次数排名 |

### 扩展指标（10项 — 全部完成，冲优秀）
| # | 指标 | 计算公式 | 分析价值 |
|---|------|---------|---------|
| E1 | 行为类型统计 | COUNT by behavior_type | 用户行为偏好 |
| E2 | 行为占比分析 | 各类型 / 总量 | 转化漏斗基础 |
| E3 | 商品销售额Top10 | SUM(price) by goods_no | 营收贡献排行 |
| E4 | 商品销量Top10 | COUNT(buy) by goods_no | 爆款识别 |
| E5 | 门店访问量Top10 | COUNT by store_id | 流量分布 |
| E6 | 门店销售额Top10 | SUM(price) by store_id | 业绩排行 |
| E7 | 购买转化率 | buy_count / pv_count | 核心转化指标 |
| E8 | 加购转化率 | cart_count / pv_count | 购物意向强度 |
| E9 | 收藏转化率 | fav_count / pv_count | 潜在购买意愿 |
| E10 | 客单价 | total_sales / buy_count | 消费能力评估 |

## 目标规则

### 项目目标
- **等级目标**: 评优（完成全部 4 项基础指标 + 10 项扩展指标）
- **交付物**: 可运行的全链路系统 + 测试套件 + 实践报告

### 验收总标准
| 维度 | 标准 | 验证方式 |
|------|------|---------|
| 功能完整 | 14 项指标全部计算并展示 | 仪表盘页面可看到所有指标数据 |
| 端到端 | 日志生成→前端展示全链路畅通 | `scripts/start_all.sh` 一键启动 |
| 实时性 | 端到端延迟 < 90s | 生成日志后 90s 内前端更新 |
| 代码质量 | 类型注解 + 测试覆盖率 ≥ 80% | `uv run pytest tests/ -v --cov` |
| 文档完整 | 架构/API/任务/日志文档齐全 | 按任务书第 2.6 节逐项检查 |

### 禁止事项
- ❌ 跳过测试直接标记任务完成
- ❌ 未经确认引入新依赖（铁律）
- ❌ 硬编码敏感信息（密码/连接字符串）
- ❌ 修改 `docs/source/` 原始 Scala 源码
- ❌ 修改 `docs/guide*/` 和任务书原始材料

## 核心约束

### 安全红线
- 不要提交 `.env` 文件
- 不要硬编码数据库密码在代码中（从环境变量读取）
- 不要 exfiltrate 数据

### 依赖管理铁律（‼️ 最高优先级）

**严禁随意添加依赖。** 任何不在"可自由引入"清单中的新依赖，必须先向用户提问，解释该依赖的必要性和替代方案，获得确认后才能引入。

**当前已规划可用的依赖（可自由引入）：**
- Python: apache-flink, fastapi, uvicorn, sqlalchemy, pydantic, pydantic-settings, psycopg2, confluent-kafka, httpx
- Node: next, react, echarts, echarts-for-react, tailwindcss, typescript, @types/react

**以下类型必须确认：**
- 任何新增的第三方库（删一个功能也不准私自加依赖）
- 新增数据库驱动
- 状态管理库（如 Redux/Zustand）
- 新的 UI 组件库

### 文档维护规则

**每次代码变更后必须更新 `docs/log.md`**：
记录日期、变更内容、新增依赖（如有）、文件变更清单。
格式见 `docs/AGENTS.md`。

**修改目录结构后必须更新本文件**：
根 AGENTS.md 的目录树必须与实际文件结构一致。
新增/删除/重命名目录或关键文件 → 同步更新目录树。

### Python 规范
- 使用类型注解 (Type Hints)
- 配置统一从 `backend/config.py` 读取
- 数据库操作使用 SQLAlchemy ORM
- PyFlink 算子保持与原始 Scala 逻辑一致（便于答辩对比）
- **Python 环境/依赖使用 `uv` 管理**（见下方工具链规则）

### 前端规范
- 使用 App Router (Next.js 14+)
- 组件按功能拆分，一个图表一个组件
- API 调用统一通过 `lib/api.ts`
- 数据刷新：组合使用 SSE（实时推送）+ 轮询（兜底）
- **包管理器使用 `pnpm`，仅在 pnpm 不可用时降级 `npm`**

### 测试规则（‼️ 强制）

**任何功能任务完成后必须编写测试，全部通过后方可标记完成并进入下一步。**

- Python 测试: `pytest`，运行 `uv run pytest tests/ -v`
- 前端测试: `vitest`，运行 `pnpm test`
- 每个模块至少覆盖：正常输入、边界情况、错误处理
- 测试结果必须记录到 `docs/log.md`
- 详见 `tests/AGENTS.md`

### 工具链规则

| 语言 | 包管理 | 运行命令 |
|------|--------|---------|
| Python | **uv** | `uv pip install <pkg>` / `uv run <cmd>` |
| Node.js | **pnpm** (首选) → npm (降级) | `pnpm install` / `pnpm <script>` |

- Python 依赖安装: `cd /mnt/data/Projects/course-design && uv pip install <package>`
- 前端依赖安装: `cd frontend && pnpm install`
- 不要在项目中使用 pip 或 npm 直接安装依赖

### 快速开始（规划中，尚未全部实现）

```bash
# 1. 启动基础设施（参考用，实际走实训平台）
# docker compose up -d

# 2. 安装 Python 依赖
uv pip install -r requirements.txt

# 3. 初始化数据库
uv run python scripts/init_db.py

# 4. 启动日志生成
uv run python -m log_generator.scheduler &

# 5. 启动 PyFlink job
uv run python -m pipeline.main

# 6. 启动后端
uv run uvicorn backend.main:app --reload --port 8000

# 7. 启动前端
cd frontend && pnpm install && pnpm dev

# 8. 运行测试
uv run pytest tests/ -v
```

## 原始文档

`docs/` 目录下的任务书和 guide 为原始材料，作为需求权威参考，只读勿改。
