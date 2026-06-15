#!/bin/bash
# start_all.sh — 一键启动开发环境
set -e

PROJECT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$PROJECT_DIR"

echo "============================================"
echo "  电商用户行为实时分析系统 — 一键启动"
echo "============================================"
echo ""

# ── 1. 基础设施 ──
echo "[1/6] 启动 Docker 基础设施 (Kafka + PostgreSQL)..."
docker compose up -d 2>/dev/null || echo "  (Docker 已运行或不可用，跳过)"
sleep 3

# ── 2. 数据库初始化 ──
echo "[2/6] 初始化数据库..."
if docker ps --filter "name=postgres" --format "{{.Names}}" | grep -q postgres; then
    docker exec -i course-postgres psql -U ecommerce -d ecommerce_realtime \
        < scripts/init_db.sql 2>/dev/null || echo "  (数据库已初始化，跳过)"
else
    echo "  (PostgreSQL 未运行，后端将使用 SQLite)"
fi

# ── 3. Kafka Topic ──
echo "[3/6] 创建 Kafka Topic..."
if docker ps --filter "name=kafka" --format "{{.Names}}" | grep -q kafka; then
    docker exec course-kafka /opt/kafka/bin/kafka-topics.sh \
        --bootstrap-server localhost:9092 \
        --create --topic shop --partitions 1 --replication-factor 1 \
        --if-not-exists 2>/dev/null || echo "  (Topic 已存在，跳过)"
fi

# ── 4. 日志生成器 ──
echo "[4/6] 启动日志生成器 (后台)..."
mkdir -p data/logs
uv run python -m log_generator.scheduler --output-dir ./data/logs --interval 60 --batch-size 1000 &
LOG_PID=$!
echo "  PID: $LOG_PID"

# ── 5. 后端 API ──
echo "[5/6] 启动 FastAPI 后端 (后台, :8000)..."
uv run uvicorn backend.main:app --host 0.0.0.0 --port 8000 &
API_PID=$!
echo "  PID: $API_PID"

# ── 6. 前端 ──
echo "[6/6] 启动 Next.js 前端 (:3000)..."
cd frontend && pnpm dev &
FRONTEND_PID=$!
echo "  PID: $FRONTEND_PID"

echo ""
echo "============================================"
echo "  服务已全部启动"
echo "============================================"
echo "  前端:        http://localhost:3000"
echo "  后端 API:    http://localhost:8000/api/v1/health"
echo "  API 文档:    http://localhost:8000/docs"
echo ""
echo "  日志生成 PID:  $LOG_PID"
echo "  后端 API PID:  $API_PID"
echo "  前端 PID:      $FRONTEND_PID"
echo ""
echo "  停止命令: kill $LOG_PID $API_PID $FRONTEND_PID"
echo "============================================"

# 等待前台进程
wait
