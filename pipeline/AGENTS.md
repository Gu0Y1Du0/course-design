# pipeline/ — PyFlink 流处理模块

从 Kafka 消费电商日志，PyFlink 流式计算基础+扩展指标，写入 PostgreSQL。

## 技术栈

- Apache Flink 1.18+ (PyFlink)
- Flink Kafka Connector
- Flink Streaming API (DataStream)
- PostgreSQL JDBC / Python DB-API

## 目录结构

```
pipeline/
├── AGENTS.md              # 本文件
├── __init__.py
├── main.py                # Flink Job 入口 — 组装所有算子
├── source.py              # Kafka Source 创建
├── processors/            # 指标计算算子
│   ├── __init__.py
│   ├── visit_count.py     # B1: 每日访问量
│   ├── sale_volume.py     # B2: 每日销售额
│   ├── store_sale.py      # B3: 每门店销售额
│   ├── goods_ranking.py   # B4: 商品销量 Top10
│   └── extensions.py      # E1-E10: 全部扩展指标
└── sinks/
    ├── __init__.py
    └── postgres_sink.py   # 自定义 PostgreSQL Sink (UDF)
```

## 原始 Scala → Python 映射

| Scala 类 | Python 版本 | 功能 |
|----------|------------|------|
| SaleVolumn.scala | processors/sale_volume.py + visit_count.py | 访问量+销售额 |
| StoreSale.scala | processors/store_sale.py | 门店销售额 |
| GoodsOrder.scala | processors/goods_ranking.py | 商品销量Top10 |
| SaleSQLSink.scala | sinks/postgres_sink.py | PostgreSQL写入 |
| StoreSQLSink.scala | sinks/postgres_sink.py | (泛型复用) |
| StringAndDouble.scala | (Python tuple) | 不需要类 |
| date_store_sale.scala | (Python tuple/dict) | 不需要类 |

## 数据流处理 Pipeline

```
Kafka "shop" topic
    │
    ▼
┌──────────────────┐
│ source.py        │  FlinkKafkaConsumer
│ create_source()  │  SimpleStringSchema
└──────┬───────────┘
       │ DataStream[String]
       ▼
┌──────────────────┐
│ map + filter     │  解析 CSV → 过滤空行/字段缺失
│ (内联在各自      │  .map(x => x.split(","))
│  processor 中)   │  .filter(x => len(x) == 11)
└──────┬───────────┘
       │ DataStream[list[str]]
       ▼
┌──────────────────────────────────────────────┐
│              指标计算 (分流)                   │
│                                               │
│  ┌─ visit_count(sale_volume 共用)            │
│  │   keyBy(date) → TumblingWindow(60s)       │
│  │   → aggregate(count, sum_price)           │
│  │   → PostgreSQL Sink → visitcount_everyday │
│  │   → PostgreSQL Sink → salevolume          │
│  │                                           │
│  ├─ store_sale                               │
│  │   filter(buy) → keyBy(date,store)         │
│  │   → TumblingWindow(60s) → sum(price)      │
│  │   → PostgreSQL Sink → store_sale          │
│  │                                           │
│  ├─ goods_ranking                            │
│  │   filter(buy) → keyBy(date,goods_no)      │
│  │   → TumblingWindow(60s) → ProcessWindowFn │
│  │   → sort desc → take(10)                  │
│  │   → PostgreSQL Sink → goods_ranking       │
│  │                                           │
│  └─ extensions (所有扩展指标)                 │
│      behavior_stats / conversion_rates /     │
│      store_visit_top10 / avg_order_value     │
│      ...                                     │
└──────────────────────────────────────────────┘
```

## 关键代码模板

### source.py
```python
from pyflink.datastream import StreamExecutionEnvironment
from pyflink.datastream.connectors.kafka import FlinkKafkaConsumer
from pyflink.common.serialization import SimpleStringSchema

def create_source(env: StreamExecutionEnvironment,
                  bootstrap_servers: str,
                  topic: str,
                  group_id: str):
    props = {
        "bootstrap.servers": bootstrap_servers,
        "group.id": group_id,
    }
    consumer = FlinkKafkaConsumer(
        topics=topic,
        deserialization_schema=SimpleStringSchema(),
        properties=props,
    )
    consumer.set_start_from_earliest()
    return env.add_source(consumer)
```

### processors/sale_volume.py（含 visit_count）
```python
def process_sale_volume(stream):
    """同时计算每日访问量和每日销售额"""
    # 对应原始 Scala:
    # stream.map(x => x.split(","))
    #   .filter(x => x.nonEmpty && x.length == 11)
    #   .map{x => if(x(7).contains("buy"))(x(10),(x(5).toDouble,1.0))
    #             else (x(10),(0.0,1.0))}
    #   .keyBy(0).timeWindow(Time.minutes(1))
    #   .reduce((x,y)=>(x._1,(x._2._1+y._2._1,x._2._2+y._2._2)))
    ...
```

### sinks/postgres_sink.py
```python
from pyflink.datastream.functions import RichSinkFunction

class PostgresSink(RichSinkFunction):
    """通用 PostgreSQL Sink — 替代 SaleSQLSink + StoreSQLSink"""
    def __init__(self, table: str, columns: list[str]):
        self.table = table
        self.columns = columns
        ...

    def invoke(self, value, context):
        # psycopg2 INSERT
        ...
```

## 目标规则

### 模块目标
从 Kafka 消费日志数据，通过 PyFlink DataStream API 实时计算 4 项基础指标 + 10 项扩展指标，写入 PostgreSQL。

### 量化验收标准
| 维度 | 标准 | 验证方式 |
|------|------|---------|
| 基础指标 | B1-B4 全部正确计算 | print() 输出 + PostgreSQL 数据核对 |
| 扩展指标 | E1-E10 全部正确计算 | print() 输出 + PostgreSQL 数据核对 |
| 逻辑一致性 | 与原始 Scala 参考实现逻辑一致 | 对照 `docs/source/源码/*.scala` 逐项验证 |
| 端到端延迟 | < 90s（日志生成 → PostgreSQL 写入） | 时间戳差值 |
| 窗口聚合 | 60s TumblingWindow，无丢数据 | 窗口内 count 与原始数据条数一致 |
| 错误处理 | 空行/字段缺失过滤，除零保护 | 注入异常数据不崩溃 |

### Scala → Python 映射规则
- **必须保持**: 窗口大小(60s)、聚合逻辑、分组键(keyBy 字段)、排序规则(desc)
- **可以改进**: 代码风格（类型注解、函数拆分）、Sink 通用性、错误处理
- **不需要逐字翻译**: Python tuple/dict 替代 Scala case class

### 禁止事项
- ❌ 修改原始 Scala 定义的核心业务逻辑（窗口、分组、排序）
- ❌ 跳过 Kafka Source 的 earliest offset 配置
- ❌ PostgreSQL Sink 不做连接池和事务管理
- ❌ 转化率计算不处理除零情况

## 依赖管理铁律

**可自由引入：**
- pyflink 及其子模块（datastream, table, common）
- pyflink 官方 connectors (kafka, jdbc)
- psycopg2 (PostgreSQL sink)

**需要确认：**
- 其他流处理框架 (Faust, Bytewax — 绝对不要)
- 非官方 Flink connector

## 测试要求

完成每个 processor 后必须写测试，放入 `tests/test_pipeline/`。
至少测试: 解析逻辑、过滤条件、聚合结果正确性、Top10 排序。

```bash
uv run pytest tests/test_pipeline/ -v
```

## 启动命令

```bash
# 本地运行 Flink Job
uv run python -m pipeline.main

# 或提交到 Flink 集群（规划中）
# flink run -py pipeline/main.py
```
