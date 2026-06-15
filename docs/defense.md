# defense.md — 答辩演示脚本

## 演示流程（约 5 分钟）

### 1. 项目概述 (30s)
- 项目名称：电商用户行为实时分析与可视化系统
- 技术栈：Python(PyFlink) + Kafka + Flume + PostgreSQL + FastAPI + Next.js
- 功能：14 项指标实时计算与可视化（4 基础 + 10 扩展）

### 2. 全链路启动 (60s)

```bash
# 一键启动
bash scripts/start_all.sh

# 或分步启动:
# 1. docker compose up -d                    # Kafka + PostgreSQL
# 2. uv run python -m log_generator.scheduler &  # 日志生成
# 3. uv run uvicorn backend.main:app &       # 后端 API (:8000)
# 4. cd frontend && pnpm dev &               # 前端 (:3000)
```

### 3. 数据流演示 (60s)
- 打开 http://localhost:3000 展示仪表盘
- 展示 SSE 实时连接状态（绿灯）
- 展示 KPI 卡片、趋势图、行为分布、排行榜
- 说明数据流：log_generator → Kafka → PyFlink → PostgreSQL → FastAPI → Next.js

### 4. 核心代码展示 (90s)
- **pipeline/utils.py**: 纯逻辑函数提取（可测试）
- **pipeline/processors/**: 4 基础 + 10 扩展指标
- **backend/routers/metrics.py**: 12 个 REST 端点
- **frontend/components/Dashboard.tsx**: 仪表盘组件树

### 5. 测试展示 (30s)

```bash
uv run pytest tests/ -v
# 输出: 70+ tests passed
# test_log_generator: 27 tests
# test_pipeline: 60 tests
# test_backend: 7 tests
```

### 6. 创新点总结 (30s)
- Python PyFlink 替代原始 Scala，降低实现复杂度
- 纯逻辑层 + PyFlink 胶水分层架构，便于测试
- SSE 实时推送 + 轮询兜底的数据刷新策略
- 通用 PostgresSink 适配多表写入
- 完整的测试覆盖（正常/边界/错误）

## 常见 Q&A

| 问题 | 回答 |
|------|------|
| 为什么用 PyFlink 不用 Scala？ | Python 更易维护，逻辑一致性通过对照原始 Scala 验证 |
| 如何保证数据不丢失？ | Kafka earliest offset + Flume fileSuffix=.COMPLETED |
| 转化率如何计算？ | 同一窗口统计各行为数，safe_divide 除零保护 |
| 前端如何实时更新？ | SSE 推送 + 30s 轮询兜底 |
| 数据库为什么用 PostgreSQL 替代 MySQL？ | 更现代的 SQL 标准支持，ORM 兼容性好 |

## 演示环境要求
- Docker (Kafka + PostgreSQL)
- Python 3.11+ (uv 管理依赖)
- Node.js 18+ (pnpm 管理依赖)
- 实训平台（PyFlink + Flume 运行时）
