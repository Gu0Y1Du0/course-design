# guide.md — 开发指南

电商用户行为实时分析与可视化系统 — 开发、调试、部署命令速查。

## 目录

- [环境要求](#环境要求)
- [初始化](#初始化)
- [一键启动](#一键启动)
- [分步启动](#分步启动)
- [测试](#测试)
- [容器管理](#容器管理)
- [前后端调试](#前后端调试)
- [常用命令速查](#常用命令速查)

---

## 环境要求

| 工具 | 版本 | 用途 |
|------|------|------|
| Python | 3.11+ | 后端 + 日志生成 + PyFlink |
| uv | latest | Python 包管理 |
| Node.js | 18+ | 前端 |
| pnpm | latest | Node 包管理 |
| Docker | 20+ | Kafka + PostgreSQL 容器 |
| Java | 21 (OpenJDK) | PyFlink 运行时（需设置 `JAVA_HOME`） |

---

## 初始化

```bash
cd /mnt/data/Projects/course-design

# 1. Python 依赖
uv sync
uv pip install apache-flink              # PyFlink 流处理
# 如果上面失败，先设置 JAVA_HOME:
# export JAVA_HOME=/usr/lib/jvm/java-21-openjdk

# 2. 前端依赖
cd frontend && pnpm install && cd ..

# 3. Docker 基础设施
docker compose up -d

# 4. 数据库初始化（仅首次）
docker exec -i course-postgres psql -U ecommerce -d ecommerce_realtime < scripts/init_db.sql
# 若 PostgreSQL 容器未运行，后端会自动使用 SQLite
```

---

## 一键启动

```bash
# 启动全部服务（Kafka + PG + log_generator + API + 前端）
bash scripts/start_all.sh
```

服务端口：
- 前端: `http://localhost:3000`
- 后端 API: `http://localhost:8000`
- API 文档: `http://localhost:8000/docs`
- Kafka: `localhost:9092`
- PostgreSQL: `localhost:5432`

首次打开前端如无数据，页面会自动调用 demo seed 生成 30 天模拟数据。

---

## 分步启动

### 1. 基础设施

```bash
docker compose up -d                    # Kafka + PostgreSQL
docker compose ps                       # 查看状态
docker compose down                     # 停止
```

### 2. 日志生成器

```bash
# 单次生成
uv run python -m log_generator.generator ./data/logs/ --batch-size 1000

# 定时调度（每 60 秒）
uv run python -m log_generator.scheduler --output-dir ./data/logs --interval 60
```

### 3. PyFlink 流处理（需实训平台或本地 Flink 集群）

```bash
export JAVA_HOME=/usr/lib/jvm/java-21-openjdk
uv run python -m pipeline.main
```

### 4. 后端 API

```bash
# 开发模式（热重载）
uv run uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000

# 生产模式
uv run uvicorn backend.main:app --host 0.0.0.0 --port 8000
```

### 5. 前端

```bash
cd frontend

# 开发模式
pnpm dev

# 生产构建
pnpm build
pnpm start
```

---

## 测试

### 全部测试

```bash
uv run pytest tests/ -v
```

### 分模块测试

```bash
# 日志生成模块
uv run pytest tests/test_log_generator/ -v

# 流处理模块（纯逻辑，无需 PyFlink）
uv run pytest tests/test_pipeline/ -v

# 后端 API
uv run pytest tests/test_backend/ -v
```

### 覆盖率

```bash
uv run pytest tests/ -v --cov=. --cov-report=term-missing
```

### 前端 TypeScript 检查

```bash
cd frontend && pnpm build        # 构建时自动类型检查
```

---

## 容器管理

### Kafka

```bash
# 查看 topic
docker exec course-kafka /opt/kafka/bin/kafka-topics.sh \
  --bootstrap-server localhost:9092 --list

# 创建 topic
docker exec course-kafka /opt/kafka/bin/kafka-topics.sh \
  --bootstrap-server localhost:9092 --create \
  --topic shop --partitions 1 --replication-factor 1

# 查看 topic 详情
docker exec course-kafka /opt/kafka/bin/kafka-topics.sh \
  --bootstrap-server localhost:9092 --describe --topic shop

# 消费消息（查看数据）
docker exec course-kafka /opt/kafka/bin/kafka-console-consumer.sh \
  --bootstrap-server localhost:9092 --topic shop --from-beginning --max-messages 10

# 查看消费者组
docker exec course-kafka /opt/kafka/bin/kafka-consumer-groups.sh \
  --bootstrap-server localhost:9092 --list
```

### PostgreSQL

```bash
# 进入 psql
docker exec -it course-postgres psql -U ecommerce -d ecommerce_realtime

# 查看所有表
docker exec course-postgres psql -U ecommerce -d ecommerce_realtime -c "\dt"

# 查看某表数据（前 10 条）
docker exec course-postgres psql -U ecommerce -d ecommerce_realtime \
  -c "SELECT * FROM visitcount_everyday ORDER BY datetime DESC LIMIT 10;"

# 查看记录数
docker exec course-postgres psql -U ecommerce -d ecommerce_realtime \
  -c "SELECT 'visitcount_everyday' AS tbl, COUNT(*) FROM visitcount_everyday
      UNION ALL SELECT 'salevolume', COUNT(*) FROM salevolume
      UNION ALL SELECT 'behavior_stats', COUNT(*) FROM behavior_stats
      UNION ALL SELECT 'goods_ranking', COUNT(*) FROM goods_ranking;"

# 重新初始化数据库
docker exec -i course-postgres psql -U ecommerce -d ecommerce_realtime \
  < scripts/init_db.sql
```

### Docker 常用操作

```bash
docker compose up -d       # 启动
docker compose down        # 停止并删除容器
docker compose restart     # 重启
docker compose logs -f     # 查看日志（实时）
docker compose logs kafka  # 只看 Kafka 日志
docker compose ps          # 查看运行状态
```

---

## 前后端调试

### 后端 API 调试

```bash
# 健康检查
curl http://localhost:8000/api/v1/health

# 查看 API 文档（Swagger UI）
# 浏览器打开 http://localhost:8000/docs

# Demo 数据注入
curl -X POST http://localhost:8000/api/v1/demo/seed

# 仪表盘数据
curl http://localhost:8000/api/v1/metrics/dashboard | python3 -m json.tool

# 各指标端点
curl "http://localhost:8000/api/v1/metrics/visit-count?limit=5"
curl "http://localhost:8000/api/v1/metrics/sale-volume?limit=5"
curl "http://localhost:8000/api/v1/metrics/store-sale?date=2026-06-15"
curl "http://localhost:8000/api/v1/metrics/goods-ranking?limit=10"
curl "http://localhost:8000/api/v1/metrics/behavior-stats"
curl "http://localhost:8000/api/v1/metrics/conversion-rates"
curl "http://localhost:8000/api/v1/metrics/avg-order-value"
curl "http://localhost:8000/api/v1/metrics/store-visit-ranking"
curl "http://localhost:8000/api/v1/metrics/store-sale-ranking"
curl "http://localhost:8000/api/v1/metrics/goods-sale-ranking"

# SSE 实时流（Ctrl+C 停止）
curl -N http://localhost:8000/api/v1/realtime/stream
```

### 前端调试

```bash
cd frontend

# 开发模式（热刷新 + 错误覆盖）
pnpm dev

# 生产模式（预渲染检查）
pnpm build && pnpm start

# TypeScript 类型检查
pnpm build   # 构建时自动执行
```

### 日志生成器调试

```bash
# 生成少量日志查看
uv run python -m log_generator.generator /tmp/test --batch-size 5
cat /tmp/test/*.log

# 验证字段数（应为 11）
head -1 /tmp/test/*.log | tr ',' '\n' | wc -l

# Python Kafka 生产者（本地模拟 Flume）
uv run python scripts/kafka_producer.py --input-dir ./data/logs/

# 持续监控模式
uv run python scripts/kafka_producer.py --input-dir ./data/logs/ --watch --interval 5
```

---

## 常用命令速查

```bash
# ── Python 环境 ──
uv sync                          # 安装/同步依赖
uv pip list                      # 查看已安装包
uv run python -c "import pyflink; print('PyFlink OK')"

# ── 前端环境 ──
cd frontend
pnpm install                     # 安装依赖
pnpm add <package>               # 添加依赖
pnpm dev                         # 开发服务器 (:3000)
pnpm build                       # 构建 + 类型检查

# ── 测试 ──
uv run pytest tests/ -v                           # 全部测试
uv run pytest tests/test_log_generator/ -v        # 日志测试
uv run pytest tests/test_pipeline/ -v             # 流处理测试
uv run pytest tests/test_backend/ -v              # 后端测试
uv run pytest tests/ -v --cov=. --cov-report=term # 覆盖率

# ── 数据 ──
curl -X POST localhost:8000/api/v1/demo/seed     # 生成 30 天 demo 数据

# ── 清理 ──
rm -rf data/logs/*               # 清理日志文件
rm -f course_design.db           # 删除 SQLite 数据库
docker compose down -v           # 停止容器并删除数据卷
```

---

## 端口一览

| 端口 | 服务 | 说明 |
|------|------|------|
| 3000 | Next.js 前端 | pnpm dev |
| 8000 | FastAPI 后端 | uvicorn |
| 9092 | Kafka | Docker 容器 |
| 5432 | PostgreSQL | Docker 容器 |
