# architecture.md — 系统架构

## 总体架构图

```
┌─────────────────────────────────────────────────────────────────────┐
│                        用户浏览器                                    │
│                   http://localhost:3000                              │
│                Next.js SPA (React + ECharts)                        │
└───────────────────────────┬─────────────────────────────────────────┘
                            │ HTTP REST + SSE (实时推送)
                            ▼
┌─────────────────────────────────────────────────────────────────────┐
│                     FastAPI Backend (:8000)                          │
│  ┌─────────────┐  ┌──────────────┐  ┌────────────────┐             │
│  │ metrics.py  │  │ realtime.py  │  │  database.py   │             │
│  │ REST API    │  │ SSE 推送     │  │  SQLAlchemy    │             │
│  └──────┬──────┘  └──────┬───────┘  └───────┬────────┘             │
└─────────┼────────────────┼──────────────────┼──────────────────────┘
          │                │                  │
          ▼                ▼                  ▼
┌─────────────────────────────────────────────────────────────────────┐
│                       PostgreSQL / SQLite                            │
│  Tables: visitcount_everyday, salevolume, store_sale,               │
│          goods_ranking, behavior_stats, conversion_rates, ...       │
└─────────────────────────────────────────────────────────────────────┘
          ▲                ▲
          │                │
┌─────────┴────────────────┴─────────────────────────────────────────┐
│                      PyFlink 流处理层                                │
│  ┌──────────────────────────────────────────────────────────┐      │
│  │  Kafka Source → Map(解析CSV) → Filter → KeyBy →          │      │
│  │  TumblingWindow(60s) → Aggregation → PostgreSQL Sink     │      │
│  └──────────────────────────────────────────────────────────┘      │
│                                                                     │
│  基础指标: visit_count | sale_volume | store_sale | goods_ranking  │
│  扩展指标: behavior_stats | conversion_rates | topN_queries         │
└─────────────────────────────────────────────────────────────────────┘
          ▲
          │
┌─────────┴──────────────────────────────────────────────────────────┐
│                        Kafka Message Queue                          │
│                   Topic: "shop" (1 partition)                       │
└─────────────────────────────────────────────────────────────────────┘
          ▲
          │
┌─────────┴──────────────────────────────────────────────────────────┐
│                       Flume 数据采集                                 │
│              Spooldir Source → Memory Channel → Kafka Sink          │
│             监听目录: ./data/logs/                                   │
└─────────────────────────────────────────────────────────────────────┘
          ▲
          │
┌─────────┴──────────────────────────────────────────────────────────┐
│                    log_generator (Python)                            │
│     crontab / scheduler → 每60秒生成1000条 → 写入 ./data/logs/      │
└─────────────────────────────────────────────────────────────────────┘
```

## 数据流详解

### 阶段 1: 日志生成
- `log_generator/generator.py` 模拟电商用户行为
- 11个字段，逗号分隔，每行为一条记录
- 定时任务（crontab 或 Python scheduler）每60秒生成1000条
- 输出到 `./data/logs/` 目录

### 阶段 2: Flume 采集
- Spooldir Source 监听 `./data/logs/`
- 采集完成后文件标记为 `.COMPLETED`
- Memory Channel 缓冲
- Kafka Sink 写入 topic "shop"

### 阶段 3: Kafka 缓存
- Topic: shop, 1 partition, 1 replica
- 解耦数据产生与消费
- PyFlink 从 earliest offset 开始消费

### 阶段 4: PyFlink 流计算（核心）
- **Kafka Source**: `FlinkKafkaConsumer` 读取 "shop" topic
- **解析**: `map(x => x.split(","))` 解析 CSV
- **过滤**: 过滤空行和字段缺失
- **滚动窗口**: 60秒 Tumbling Window
- **聚合**: 按日期/门店/商品分组求和
- **写入**: 自定义 PostgreSQL Sink

### 阶段 5: FastAPI 查询
- REST API 从 PostgreSQL 读取最新结果
- SSE 端点推送实时更新
- 核心端点: `/api/v1/metrics/*`

### 阶段 6: Next.js 前端
- ECharts 图表渲染
- SSE 实时更新仪表盘
- 响应式布局

## 模块职责

| 模块 | 职责 | 输入 | 输出 |
|------|------|------|------|
| log_generator | 模拟数据生成 | 随机策略配置 | CSV 日志文件 |
| Flume | 文件采集 | 日志目录 | Kafka 消息 |
| Kafka | 消息缓存 | Flume 消息 | 消费者消息 |
| pipeline | 流式计算 | Kafka 消息 | PostgreSQL 数据行 |
| backend | API 服务 | 数据库查询 | JSON / SSE |
| frontend | 可视化 | API 响应 | 图表页面 |
