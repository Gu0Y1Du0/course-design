#!/bin/bash
# stop_all.sh — 一键关闭开发环境
# 与 scripts/start_all.sh 对应，完整关闭所有服务

PROJECT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$PROJECT_DIR"

echo "============================================"
echo "  电商用户行为实时分析系统 — 一键关闭"
echo "============================================"
echo ""

STOPPED=0
SKIPPED=0

# ── 1. 停止日志生成器 ──
echo "[1/4] 停止日志生成器..."
if pkill -f "log_generator.scheduler" 2>/dev/null; then
    echo "  已停止"
    ((STOPPED++))
else
    echo "  (未运行，跳过)"
    ((SKIPPED++))
fi

# ── 2. 停止 Next.js 前端 (:3000) ──
echo "[2/4] 停止前端 (Next.js :3000)..."
FRONTEND_STOPPED=false
# 先通过进程名杀
pkill -f "next dev" 2>/dev/null && FRONTEND_STOPPED=true
# 再通过端口兜底
if lsof -ti:3000 &>/dev/null; then
    kill "$(lsof -ti:3000)" 2>/dev/null
    FRONTEND_STOPPED=true
fi
if $FRONTEND_STOPPED; then
    echo "  已停止 (端口 3000 释放)"
    ((STOPPED++))
else
    echo "  (未运行，跳过)"
    ((SKIPPED++))
fi

# ── 3. 停止 FastAPI 后端 (:8000) ──
echo "[3/4] 停止后端 (FastAPI :8000)..."
BACKEND_STOPPED=false
pkill -f "uvicorn backend.main" 2>/dev/null && BACKEND_STOPPED=true
if lsof -ti:8000 &>/dev/null; then
    kill "$(lsof -ti:8000)" 2>/dev/null
    BACKEND_STOPPED=true
fi
if $BACKEND_STOPPED; then
    echo "  已停止 (端口 8000 释放)"
    ((STOPPED++))
else
    echo "  (未运行，跳过)"
    ((SKIPPED++))
fi

# ── 4. 停止 Docker 容器 ──
echo "[4/4] 停止 Docker 基础设施..."
if docker compose down 2>/dev/null; then
    echo "  Kafka + PostgreSQL 已停止"
    ((STOPPED++))
else
    echo "  (Docker 未运行或不可用，跳过)"
    ((SKIPPED++))
fi

echo ""
echo "============================================"
echo "  所有服务已关闭"
echo "============================================"
echo "  停止: ${STOPPED}  跳过: ${SKIPPED}"
