# tasks.md — 项目任务主文档

基于 Flume+Kafka+PyFlink 的电商用户行为实时分析与可视化系统。完整任务记录，包含任务 ID、详细描述、依赖关系、验收标准、状态跟踪。

> **与 todo.md 的关系**: 本文档是**完整任务记录**（所有任务详情+验收标准），[todo.md](../todo.md) 是**当前行动清单**（精简版，日常勾选用）。任务完成后，在 todo.md 勾选，同时在本文档更新状态。

## 状态图例

| 标记 | 含义 |
|------|------|
| ⬜ 待开始 | 尚未启动 |
| 🔄 进行中 | 正在开发 |
| ✅ 已完成 | 开发+测试通过+log.md记录 |
| ⏸️ 阻塞 | 等待依赖完成 |
| ❌ 取消 | 不再需要 |

---

## 阶段 0: 开发环境搭建

| 任务 ID | 任务 | 描述 | 依赖 | 预估 | 状态 |
|---------|------|------|------|------|------|
| T0-1 | Docker 环境启动 | `docker compose up -d` 启动 Kafka + PostgreSQL；验证 Kafka topic "shop" 创建及生产/消费；验证 PostgreSQL 连接 | 无 | 0.5h | ✅ |
| T0-2 | Python 虚拟环境配置 | 通过 `uv sync` 安装核心依赖；PyFlink 为 pipeline 可选依赖，本地不安装（由实训平台提供） | 无 | 1h | ✅ |
| T0-3 | 前端依赖安装 | `cd frontend && pnpm install`；验证 `pnpm dev` 可启动 Next.js 开发服务器（14.2.35，~2s 启动） | 无 | 0.2h | ✅ |

**阶段 0 验收标准:**
- [x] `docker compose ps` 显示 Kafka + PostgreSQL 运行中
- [x] Kafka topic "shop" 已创建并可生产消息
- [x] `uv run python -c "import fastapi, sqlalchemy, pydantic, pytest"` 全部通过（PyFlink 为 pipeline 可选依赖，本地不安装）
- [x] `cd frontend && pnpm dev` 在 localhost:3000 可访问（Next.js 14.2.35, ~2s 启动）

---

## 阶段 1: 日志生成模块

| 任务 ID | 任务 | 描述 | 输入文件 | 输出文件 | 依赖 | 预估 | 状态 |
|---------|------|------|---------|---------|------|------|------|
| T1-1 | 实现 fields.py 字段生成 | 11 个字段的生成逻辑：rowkey(唯一性保证)、username、age、sex、goods_no、goods_price、store_id、behavior_type、phone、email、date | `log_generator/fields.py` | 同上 | T0-2 | 0.5h | ✅ |
| T1-2 | 实现 generator.py CLI 入口 | 补充 CLI argparse 入口：`python -m log_generator.generator ./data/logs/ --batch-size 1000`；文件名含微秒防冲突 | `log_generator/generator.py` | 同上 | T1-1 | 0.5h | ✅ |
| T1-3 | 实现 scheduler.py 定时调度 | Python schedule 库实现每 60 秒自动调用 `write_batch()`；支持优雅退出 (Ctrl+C/SIGTERM)；argparse 可配置参数 | `log_generator/scheduler.py` | 同上 | T1-2 | 0.3h | ✅ |

**阶段 1 验收标准:**
- [x] 运行 `python -m log_generator.generator ./data/logs/ --batch-size 10` 生成 10 条日志
- [x] 每条日志有 11 个逗号分隔字段
- [x] rowkey 在 10000 条中 100% 唯一
- [x] 测试通过: `uv run pytest tests/test_log_generator/ -v` (27 passed)
- [x] CLI 可用: `uv run python -m log_generator.generator <dir> --batch-size N`

---

## 阶段 2: Flume + Kafka 数据采集链路

| 任务 ID | 任务 | 描述 | 依赖 | 预估 | 状态 |
|---------|------|------|------|------|------|
| T2-1 | 创建 Kafka topic | Topic "shop", partition=1, replication=1；已于阶段 0 创建并验证 | T0-1 | 0.2h | ✅ |
| T2-2 | 编写 Flume 配置文件 | Source: spooldir (`./data/logs/`); Channel: memory; Sink: KafkaSink → topic "shop"；含本地/实训双配置注释 | T1-3, T2-1 | 1h | ✅ |
| T2-3 | 端到端验证采集链路 | log_generator → kafka_producer(模拟Flume) → Kafka consumer；Python 消费者确认 11 字段完整到达 | T2-2 | 0.5h | ✅ |

**阶段 2 验收标准:**
- [x] Kafka consumer 能消费到 log_generator 生成的日志（Python consumer 确认 13 条消息）
- [x] 日志字段完整（11 个字段，无截断）
- [x] 文件处理后标记为 `.COMPLETED`（kafka_producer.py 模拟 Flume 行为）
- [x] Flume 配置文件就绪（`scripts/flume-spool-memory-kafka.conf`，适配实训平台部署）

---

## 阶段 3: PyFlink 流计算 — 基础指标（4 项）

| 任务 ID | 任务 | 指标 | 对应 Scala | 描述 | 依赖 | 预估 | 状态 |
|---------|------|------|-----------|------|------|------|------|
| T3-1 | source.py Kafka Source | — | — | FlinkKafkaConsumer 连接 localhost:9092, group.id="fk_shop", earliest offset, SimpleStringSchema | T2-3 | 1h | ✅ |
| T3-2 | visit_count + sale_volume | B1, B2 | SaleVolumn.scala | 纯逻辑层→utils.py；PyFlink: map→filter→map→keyBy(date)→TumblingWindow(60s)→sum | T3-1 | 1.5h | ✅ |
| T3-3 | store_sale | B3 | StoreSale.scala | filter(buy)→map((date,store_id),price)→keyBy→window→sum | T3-1 | 1h | ✅ |
| T3-4 | goods_ranking | B4 | GoodsOrder.scala | ProcessWindowFunction: 窗口内 groupBy→sum→sort→take(10)；输出(no,count) | T3-1 | 1.5h | ✅ |
| T3-5 | postgres_sink | — | SaleSQLSink+StoreSQLSink | 通用 RichSinkFunction: 参数化INSERT+事务回滚+嵌套tuple扁平化 | T3-2 | 1h | ✅ |
| T3-6 | main.py Flink Job 入口 | — | — | 组装 Source+4 Processors+4 Sinks；env.execute("Ecommerce Basic Metrics")；env var 配置 | T3-2~T3-5 | 1h | ✅ |

**阶段 3 验收标准:**
- [x] 测试通过: `uv run pytest tests/test_pipeline/ -v` (43 passed)
- [x] 代码与 Scala 参考逻辑一致（SaleVolumn↔visit_count+sale_volume, StoreSale↔store_sale, GoodsOrder↔goods_ranking）
- [x] PyFlink 代码完整（source/processors/sink/main 全部实现）
- [ ] PyFlink 运行时验证（需实训平台 Flink 集群）

---

## 阶段 4: PyFlink 流计算 — 扩展指标（10 项）

| 任务 ID | 任务 | 指标 | 描述 | 依赖 | 预估 | 状态 |
|---------|------|------|------|------|------|------|
| T4-1 | 行为类型统计 + 占比 | E1, E2 | map→keyBy(type)→window→count；新增 count_by_behavior, compute_conversion_rates；Sink→behavior_stats | T3-6 | 1h | ✅ |
| T4-2 | 商品销售额 Top10 | E3 | filter(buy)→map(goods_no,price)→keyBy→window→TopNSumWindowFn→top10；Sink→goods_sale_ranking | T3-6 | 0.5h | ✅ |
| T4-3 | 商品销量 Top10 | E4 | 复用 B4 goods_ranking 逻辑，同一张表 goods_ranking | T3-6 | 0.3h | ✅ |
| T4-4 | 门店访问量 Top10 | E5 | map(store_id,1)→keyBy→window→TopNSumWindowFn→top10；Sink→store_visit_ranking | T3-6 | 0.5h | ✅ |
| T4-5 | 门店销售额 Top10 | E6 | filter(buy)→map(store_id,price)→keyBy→window→TopNSumWindowFn→top10；Sink→store_sale_ranking | T3-6 | 0.5h | ✅ |
| T4-6 | 转化率计算 | E7-E9 | ConversionRateWindowFn: 全局窗口统计→count_by_behavior→compute_conversion_rates；除零保护；Sink→conversion_rates | T3-6 | 1h | ✅ |
| T4-7 | 客单价 | E10 | AvgOrderValueWindowFn: sum(price)/count(buy)；safe_divide 除零保护；Sink→avg_order_value | T3-6 | 0.5h | ✅ |

**阶段 4 验收标准:**
- [x] 10 项扩展指标代码全部实现（E1-E10: 4 个新 Processor + E4 复用 B4）
- [x] 转化率计算有除零保护（safe_divide, pv=0 返回 0.0）
- [x] Top10 排序逻辑正确（_TopNSumWindowFn: 降序，取前 10）
- [x] main.py 已集成全部扩展指标 Sink
- [x] 测试通过: `uv run pytest tests/test_pipeline/ -v` (60 passed)

---

## 阶段 5: FastAPI 后端

| 任务 ID | 任务 | 端点 | 描述 | 依赖 | 预估 | 状态 |
|---------|------|------|------|------|------|------|
| T5-1 | config + database | — | pydantic-settings Settings class；SQLAlchemy async engine (SQLite+aiosqlite dev / PG prod)；lifespan init_db() | 无 | 0.5h | ✅ |
| T5-2 | models.py | — | 10 个 SQLAlchemy ORM 模型（全表映射，SA 2.0 Mapped 风格） | T5-1 | 0.5h | ✅ |
| T5-3 | schemas.py | — | 10 个 Pydantic 响应模型 + ApiResponse[T] 统一包装 + DashboardOut 汇总 | T5-1 | 0.3h | ✅ |
| T5-4 | metrics.py 路由 | 12 个端点 | 全部指标查询 + /dashboard 汇总；统一 {"code":200,"data":...} 格式 | T5-2, T5-3 | 1.5h | ✅ |
| T5-5 | realtime.py SSE | /realtime/stream | SSE 每 5s 推送 visit/sale/ranking 三类事件；EventSourceResponse | T5-4 | 1h | ✅ |
| T5-6 | main.py 入口 | — | CORS + 路由注册 + lifespan + /health 端点 | T5-4, T5-5 | 0.3h | ✅ |

**阶段 5 验收标准:**
- [x] `GET /api/v1/health` 返回 `{"status": "ok", "timestamp": "..."}`
- [x] 所有 10 个指标端点 + dashboard + health = 12 个端点返回 200 + 统一 JSON
- [x] SSE 端点 `/realtime/stream` 注册在 router 中
- [x] Uvicorn 启动成功（SQLite 自动建表）
- [x] 测试通过: `uv run pytest tests/test_backend/ -v` (7 passed)

---

## 阶段 6: Next.js 前端

| 任务 ID | 任务 | 组件 | 描述 | 依赖 | 预估 | 状态 |
|---------|------|------|------|------|------|------|
| T6-1 | lib/api.ts | — | fetchMetrics<T> 通用 GET + connectSSE（visit/sale/ranking 三事件+自动重连） | T5-4 | 0.5h | ✅ |
| T6-2 | MetricsCard | MetricsCard.tsx | 标题+数值+单位；loading 骨架屏；hover 阴影 | T6-1 | 0.3h | ✅ |
| T6-3 | LineChart | LineChart.tsx | ECharts 折线图：smooth+areaStyle；loading/empty 态 | T6-1 | 0.5h | ✅ |
| T6-4 | BarChart | BarChart.tsx | ECharts 柱状图：圆角；loading/empty 态 | T6-1 | 0.3h | ✅ |
| T6-5 | PieChart | PieChart.tsx | ECharts 饼图：环形+标签+百分比；loading/empty 态 | T6-1 | 0.3h | ✅ |
| T6-6 | RankingTable | RankingTable.tsx | 排名表格：序号+动态列；loading 骨架行；hover | T6-1 | 0.5h | ✅ |
| T6-7 | Dashboard | Dashboard.tsx | KPI行+趋势图+行为饼图+商品/门店排行；fetchMetrics；响应式 | T6-2~T6-6 | 0.5h | ✅ |
| T6-8 | page.tsx 首页 | page.tsx | Header+SSE连接状态指示灯+Dashboard；30s轮询兜底 | T6-7 | 0.5h | ✅ |

**阶段 6 验收标准:**
- [x] 所有 6 个组件正常渲染（`pnpm build` 零错误）
- [x] SSE 实时更新：connectSSE + 3 事件类型 + 自动重连
- [x] 轮询兜底：每 30s 刷新 Dashboard
- [x] 每个组件 4 种状态：loading(骨架屏) / data / empty("暂无数据") / error(log)
- [x] 响应式布局：KPI 2/4列 + 图表 1/2列
- [x] `pnpm build` 通过（0 TS errors）

---

## 阶段 7: 集成测试与交付

| 任务 ID | 任务 | 描述 | 依赖 | 预估 | 状态 |
|---------|------|------|------|------|------|
| T7-1 | 全链路联调 | start_all.sh 一键启动；backend+frontend 联通验证；Kafka+log_generator 数据通路验证；67 tests passed | T1~T6 全部 | 2h | ✅ |
| T7-2 | 异常处理完善 | backend: 全局异常处理器；frontend: ErrorBoundary；pipeline: safe_divide+try/except | T7-1 | 1h | ✅ |
| T7-3 | 编写实践报告 | docs/report.md: 11 章节（架构/技术栈/模块/DB/API/测试/部署/问题/文件清单/总结） | T7-1 | 4h | ✅ |
| T7-4 | 答辩准备 | docs/defense.md: 5分钟演示脚本 + 常见Q&A + 环境要求 | T7-3 | 1h | ✅ |

**阶段 7 验收标准:**
- [x] start_all.sh 一键启动脚本完成（6 步骤）
- [x] 前端构建零错误（pnpm build）
- [x] 67 tests passed (backend 7 + pipeline 60)
- [x] 实践报告 docs/report.md 完成
- [x] 答辩脚本 docs/defense.md 完成
- [x] 全局异常处理 + ErrorBoundary 就绪

---

## 依赖关系图

```
T0 (环境搭建)
├── T0-1 Docker ────────────────→ T2-1 Kafka Topic
├── T0-2 Python 环境 ──→ T1-1 fields.py
└── T0-3 前端依赖 ────────────────────────────────→ T6-1 api.ts

T1 (日志生成)
├── T1-1 fields.py [已完成] ──→ T1-2 generator CLI
└── T1-2 generator CLI ──→ T1-3 scheduler ──→ T2-2 Flume配置

T2 (Flume + Kafka)
├── T2-1 Kafka Topic ──→ T2-2 Flume配置
└── T2-2 Flume配置 ──→ T2-3 端到端验证 ──→ T3-1 source.py

T3 (基础指标) 全部依赖 T3-1
├── T3-2 visit+sale ──→ T3-5 postgres_sink
├── T3-3 store_sale ──→ T3-5
├── T3-4 goods_ranking ──→ T3-5
└── T3-5 + T3-2~4 ──→ T3-6 main.py

T3-6 (main.py) ──→ T4 (扩展指标) ──┐
T3-6 (main.py) ──→ T5 (后端 API) ──┤
                                    ├──→ T6 (前端) ──→ T7 (联调)
       (T4 和 T5 可并行开发) ───────┘
```

---

## 统计汇总

| 阶段 | 内容 | 任务数 | 已完成 | 预估工时 |
|------|------|--------|--------|---------|
| 0 | 环境搭建 | 3 | 3 | 1.7h |
| 1 | 日志生成 | 3 | 3 | 1.3h |
| 2 | Flume+Kafka | 3 | 3 | 1.7h |
| 3 | PyFlink 基础指标 | 6 | 6 | 7h |
| 4 | PyFlink 扩展指标 | 7 | 7 | 4.3h |
| 5 | FastAPI 后端 | 6 | 6 | 4.1h |
| 6 | Next.js 前端 | 8 | 8 | 3.4h |
| 7 | 联调+报告 | 4 | 4 | 8h |
| **合计** | | **40** | **40** | **~31.5h** |

---

## 维护规则

1. **任务完成后** → 更新本文档状态列 → 勾选 [todo.md](../todo.md) → 记录 [docs/log.md](log.md)
2. **新增任务** → 同步添加到 tasks.md 和 todo.md
3. **任务阻塞** → 标记 ⏸️ + 注明阻塞原因
4. **里程碑完成** → 复查本阶段验收标准 → 更新统计汇总
5. **修改目录/文件** → 同步更新本文档中的文件路径引用

---

> 最后更新: 2026-06-15
> 关联文档: [todo.md](../todo.md) | [AGENTS.md](../AGENTS.md) | [docs/AGENTS.md](AGENTS.md)
