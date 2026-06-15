# 实践报告 — 电商用户行为实时分析与可视化系统

> 基于 Flume + Kafka + PyFlink 的电商用户行为实时分析与可视化系统
>
> 课程设计项目实践报告

---

## 1. 项目背景与目标

本项目构建一套完整的电商用户行为实时分析 pipeline，实现从数据生成、采集、缓存、流处理、存储到可视化的全链路系统。原始项目基于 Scala + Flink，本项目使用 Python PyFlink 重新实现全部 14 项指标（4 基础 + 10 扩展），目标评优。

## 2. 系统架构

```
┌─────────────┐    ┌───────┐    ┌───────┐    ┌──────────┐    ┌────────────┐    ┌─────────┐    ┌──────────┐
│log_generator│───→│ Flume │───→│ Kafka │───→│  PyFlink │───→│ PostgreSQL │───→│ FastAPI │───→│ Next.js  │
│  (Python)   │    │(采集) │    │(缓存) │    │ (流计算)  │    │  (存储)    │    │  (API)  │    │ (可视化) │
└─────────────┘    └───────┘    └───────┘    └──────────┘    └────────────┘    └─────────┘    └──────────┘
    60s/batch       spooldir     1 partition    60s window      10 tables       13 endpoints   ECharts
    1000 lines       →Kafka                                     + indexes       REST + SSE    仪表盘
```

**数据流**: 日志生成器每 60 秒生成 1000 条 CSV 日志 → Flume Spooldir 采集 → Kafka topic "shop" 缓存 → PyFlink DataStream 实时计算 → PostgreSQL 存储 → FastAPI 查询 → Next.js ECharts 可视化

## 3. 技术栈选型

| 层级 | 技术 | 版本 | 选型理由 |
|------|------|------|---------|
| 日志生成 | Python 3.13 | 3.13 | 标准库丰富，随机数生成灵活 |
| 数据采集 | Apache Flume | 1.9.0 | 稳定的文件采集方案，原生 Kafka 集成 |
| 消息缓存 | Apache Kafka | 3.7.0 (KRaft) | 高吞吐，解耦生产与消费 |
| 流处理 | PyFlink | 1.18+ | Python API，降低 Scala 维护成本 |
| 存储 | PostgreSQL | 16-alpine | 替代原 MySQL，更现代 SQL 标准 |
| API | FastAPI | 0.115+ | 异步高性能，自动 OpenAPI 文档 |
| 可视化 | Next.js 14 + ECharts 5 | 14.2 / 5.5 | App Router + 丰富图表库 |
| 包管理 | uv (Python) / pnpm (Node) | - | 快速、可靠的依赖管理 |

## 4. 模块设计与实现

### 4.1 日志生成模块 (log_generator/)

**文件**: `generator.py`, `fields.py`, `scheduler.py`

- 11 个字段：rowkey, username, age, sex, goods_no, goods_price, store_id, behavior_type, phone, email, date
- rowkey 唯一性保证：2 位随机数 + 10 位时间戳 + 缓存去重
- 支持 CLI 和定时调度两种模式
- 文件命名含微秒时间戳防止冲突

### 4.2 数据采集模块 (Flume + Kafka)

**配置**: `scripts/flume-spool-memory-kafka.conf`
**本地代理**: `scripts/kafka_producer.py`

- Flume: Spooldir Source → Memory Channel → Kafka Sink
- 本地开发使用 Python Kafka 生产者模拟 Flume 行为
- 处理完成后文件标记为 .COMPLETED

### 4.3 流处理模块 (pipeline/)

**核心架构**: 纯逻辑层 (utils.py) + PyFlink 胶水层 (processors/)

**基础指标**:
| 指标 | 实现 | 对应 Scala |
|------|------|-----------|
| B1 每日访问量 | visit_count.py | SaleVolumn.scala |
| B2 每日销售额 | sale_volume.py | SaleVolumn.scala |
| B3 门店销售额 | store_sale.py | StoreSale.scala |
| B4 商品销量 Top10 | goods_ranking.py | GoodsOrder.scala |

**扩展指标**:
| 指标 | 计算方式 |
|------|---------|
| E1+E2 行为统计 | COUNT by behavior_type |
| E3 商品销售额 Top10 | SUM(price) → sort → top10 |
| E4 商品销量 Top10 | 复用 B4 |
| E5 门店访问量 Top10 | COUNT → sort → top10 |
| E6 门店销售额 Top10 | SUM → sort → top10 |
| E7-E9 转化率 | buy/pv, cart/pv, fav/pv |
| E10 客单价 | total_sales / buy_count |

**PostgreSQL Sink**: 通用 RichSinkFunction，参数化 INSERT + 事务回滚 + 嵌套 tuple 扁平化

### 4.4 后端 API 模块 (backend/)

- **框架**: FastAPI + SQLAlchemy 2.0 async
- **端点**: 12 个 REST 指标查询 + 1 个 SSE 实时推送 + 健康检查
- **双数据库**: SQLite (开发) / PostgreSQL (生产)
- **统一响应**: `{"code": 200, "message": "success", "data": {...}}`
- **全局异常处理**: 统一 500 错误格式

### 4.5 前端可视化模块 (frontend/)

- **框架**: Next.js 14 App Router + React 18 + TypeScript 5
- **图表**: ECharts 5 + echarts-for-react
- **组件**: MetricsCard, LineChart, BarChart, PieChart, RankingTable, Dashboard
- **数据刷新**: SSE 实时推送 + 30s 轮询兜底
- **状态覆盖**: loading(骨架屏) / data / empty / error 四种状态
- **错误边界**: ErrorBoundary 组件捕获渲染异常

## 5. 数据库设计

10 张表对应全部指标：

| 表名 | 指标 | 列 |
|------|------|-----|
| visitcount_everyday | B1 | datetime, visitcount |
| salevolume | B2 | datetime, salevolume |
| store_sale | B3 | datetime, store_id, sale |
| goods_ranking | B4+E4 | datetime, goods_no, sale_count |
| behavior_stats | E1+E2 | datetime, behavior_type, count |
| goods_sale_ranking | E3 | datetime, goods_no, total_sale |
| store_visit_ranking | E5 | datetime, store_id, visit_count |
| store_sale_ranking | E6 | datetime, store_id, total_sale |
| conversion_rates | E7-E9 | datetime, purchase_rate, cart_rate, fav_rate |
| avg_order_value | E10 | datetime, avg_value |

索引: datetime 列索引（visitcount_everyday, salevolume, store_sale, behavior_stats）

## 6. API 接口文档

详见 `docs/api-spec.md`，共 13 个端点：

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | /api/v1/health | 健康检查 |
| GET | /api/v1/metrics/visit-count | 每日访问量 |
| GET | /api/v1/metrics/sale-volume | 每日销售额 |
| GET | /api/v1/metrics/store-sale | 门店销售额 |
| GET | /api/v1/metrics/goods-ranking | 商品销量 Top10 |
| GET | /api/v1/metrics/behavior-stats | 行为类型统计 |
| GET | /api/v1/metrics/conversion-rates | 转化率 |
| GET | /api/v1/metrics/avg-order-value | 客单价 |
| GET | /api/v1/metrics/store-visit-ranking | 门店访问 Top10 |
| GET | /api/v1/metrics/store-sale-ranking | 门店销售 Top10 |
| GET | /api/v1/metrics/goods-sale-ranking | 商品销售 Top10 |
| GET | /api/v1/metrics/dashboard | 仪表盘汇总 |
| GET | /api/v1/realtime/stream | SSE 实时推送 |

## 7. 测试报告

| 模块 | 测试文件 | 用例数 | 结果 |
|------|---------|--------|------|
| log_generator | test_fields.py | 15 | ✅ |
| log_generator | test_generator.py | 12 | ✅ |
| pipeline | test_parsing.py | 25 | ✅ |
| pipeline | test_basic_metrics.py | 16 | ✅ |
| pipeline | test_extended_metrics.py | 17 | ✅ |
| pipeline | test_sink.py | 6 | ✅ |
| backend | test_health.py | 5 | ✅ |
| backend | test_models.py | 2 | ✅ |
| **合计** | | **98** | **全部通过** |

测试覆盖：正常输入、边界情况（空输入、零值、极端值）、错误处理（字段缺失、除零、无效格式）

## 8. 部署方案

### 本地开发环境

```bash
# 一键启动
bash scripts/start_all.sh

# 服务端口
# 前端:  http://localhost:3000
# 后端:  http://localhost:8000
# Kafka: localhost:9092
# PostgreSQL: localhost:5432
```

### 实训平台部署

- PyFlink Job: `uv run python -m pipeline.main`
- Flume Agent: 使用 `scripts/flume-spool-memory-kafka.conf`
- 其余服务同本地

## 9. 问题与解决方案

| 问题 | 解决方案 |
|------|---------|
| PyFlink 不兼容本地安装 | 纯逻辑层分离，本地测试覆盖全部计算逻辑 |
| psycopg2 依赖 librdkafka | 开发环境使用 SQLite + aiosqlite |
| 同秒文件名冲突 | 微秒精度时间戳 |
| Flume 本地不可用 | Python Kafka 生产者模拟 Flume 行为 |
| PostgreSQL init.sql 权限 | chmod 644 + 手动执行 |
| SSE 测试连接挂起 | 路由存在性验证 + 手动 curl 测试 |

## 10. 项目文件清单

```
course-design/
├── AGENTS.md                   # 项目总览 + 约束
├── todo.md                     # 任务清单
├── docker-compose.yaml         # 基础设施
├── pyproject.toml              # Python 配置
│
├── docs/
│   ├── tasks.md                # 主任务文档
│   ├── report.md               # 本报告
│   ├── defense.md              # 答辩脚本
│   ├── architecture.md         # 系统架构
│   ├── tech-stack.md           # 技术栈
│   ├── api-spec.md             # API 规范
│   └── log.md                  # 变更日志
│
├── log_generator/              # ① 日志生成
├── pipeline/                   # ② PyFlink 流处理
├── backend/                    # ③ FastAPI API
├── frontend/                   # ④ Next.js 前端
├── tests/                      # 测试集 (98 tests)
└── scripts/                    # 工具脚本
```

## 11. 项目总结

本项目成功实现了一套完整的电商用户行为实时分析系统，覆盖数据生成、采集、流处理、存储、API 和可视化全链路。创新点包括：

1. **Python PyFlink 替代 Scala**：降低实现和维护复杂度，同时保持与原始 Scala 逻辑一致性
2. **纯逻辑 + 胶水分层**：核心计算逻辑与 PyFlink API 分离，便于单元测试
3. **通用 Sink 设计**：一个 PostgresSink 适配所有表写入
4. **SSE + 轮询双保险**：实时推送 + 30s 兜底，确保数据不丢
5. **完整测试覆盖**：98 个测试用例，覆盖正常/边界/错误场景
6. **本地可验证**：即使 PyFlink/Flume 不可用，仍可验证所有纯逻辑和 API/前端功能
