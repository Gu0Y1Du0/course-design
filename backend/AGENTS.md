# backend/ — FastAPI 后端服务

从 PostgreSQL/SQLite 查询 PyFlink 写入的指标数据，通过 REST API + SSE 提供给前端。

## 技术栈

- FastAPI 0.115+ (异步 Web 框架)
- SQLAlchemy 2.0+ (ORM)
- Pydantic 2.0+ (数据验证)
- psycopg2 (PostgreSQL) / aiosqlite (SQLite)
- sse-starlette (Server-Sent Events)

## 目录结构

```
backend/
├── AGENTS.md          # 本文件
├── __init__.py
├── main.py            # FastAPI app 入口 + 生命周期
├── config.py          # 配置管理 (pydantic-settings)
├── database.py        # SQLAlchemy engine + session
├── models.py          # SQLAlchemy ORM 表模型
├── schemas.py         # Pydantic 响应模型
└── routers/
    ├── __init__.py
    ├── metrics.py     # 指标查询 REST API
    └── realtime.py    # SSE 实时推送
```

## API 端点清单

详见 docs/api-spec.md，核心端点：

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | /api/v1/health | 健康检查 |
| GET | /api/v1/metrics/visit-count | 每日访问量 |
| GET | /api/v1/metrics/sale-volume | 每日销售额 |
| GET | /api/v1/metrics/store-sale | 门店销售额 |
| GET | /api/v1/metrics/goods-ranking | 商品销量Top10 |
| GET | /api/v1/metrics/behavior-stats | 行为类型统计 |
| GET | /api/v1/metrics/conversion-rates | 转化率 |
| GET | /api/v1/metrics/avg-order-value | 客单价 |
| GET | /api/v1/metrics/store-visit-ranking | 门店访问Top10 |
| GET | /api/v1/metrics/store-sale-ranking | 门店销售Top10 |
| GET | /api/v1/metrics/goods-sale-ranking | 商品销售Top10 |
| GET | /api/v1/metrics/dashboard | 仪表盘汇总 |
| GET | /api/v1/realtime/stream | SSE 实时推送 |

## 关键代码模板

### main.py — FastAPI 入口
```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from .config import settings
from .database import init_db
from .routers import metrics, realtime

@asynccontextmanager
async def lifespan(app: FastAPI):
    # startup
    await init_db()
    yield
    # shutdown

app = FastAPI(title="电商实时分析 API", version="1.0.0", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=settings.CORS_ORIGINS, ...)
app.include_router(metrics.router, prefix="/api/v1")
app.include_router(realtime.router, prefix="/api/v1")
```

### config.py — 配置
```python
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite:///./course_design.db"
    CORS_ORIGINS: list[str] = ["http://localhost:3000"]
    ...
```

## 目标规则

### 模块目标
从 PostgreSQL/SQLite 查询 PyFlink 写入的指标数据，通过 13 个 API 端点（REST + SSE）提供给前端。

### 量化验收标准
| 维度 | 标准 | 验证方式 |
|------|------|---------|
| 端点完整 | 13 个 API 全部返回 200 | `httpx` 或 curl 逐个请求 |
| 响应格式 | 统一 `{"code": 200, "message": "success", "data": ...}` | 与 `docs/api-spec.md` 逐项对比 |
| 响应时间 | 本地 < 500ms | 浏览器 Network 面板 |
| SSE 推送 | 每 5 秒一次，事件类型 visit-update/sale-update/ranking-update | `curl -N` 监听 15 秒 |
| 错误处理 | 统一错误格式 + 非 200 不崩溃 | 传入非法参数验证 |
| 双数据库 | SQLite(dev) + PostgreSQL(prod) 均可运行 | 切换 `DATABASE_URL` 测试 |

### API 端点清单（详见 docs/api-spec.md）
| # | 方法 | 路径 | 说明 |
|---|------|------|------|
| 1 | GET | /api/v1/health | 健康检查 |
| 2 | GET | /api/v1/metrics/visit-count | 每日访问量 B1 |
| 3 | GET | /api/v1/metrics/sale-volume | 每日销售额 B2 |
| 4 | GET | /api/v1/metrics/store-sale | 门店销售额 B3 |
| 5 | GET | /api/v1/metrics/goods-ranking | 商品销量 Top10 B4 |
| 6 | GET | /api/v1/metrics/behavior-stats | 行为类型统计 E1+E2 |
| 7 | GET | /api/v1/metrics/conversion-rates | 转化率 E7-E9 |
| 8 | GET | /api/v1/metrics/avg-order-value | 客单价 E10 |
| 9 | GET | /api/v1/metrics/store-visit-ranking | 门店访问 Top10 E5 |
| 10 | GET | /api/v1/metrics/store-sale-ranking | 门店销售 Top10 E6 |
| 11 | GET | /api/v1/metrics/goods-sale-ranking | 商品销售 Top10 E3 |
| 12 | GET | /api/v1/metrics/dashboard | 仪表盘汇总 |
| 13 | GET | /api/v1/realtime/stream | SSE 实时推送 |

### 禁止事项
- ❌ 硬编码数据库连接信息（必须从环境变量/Settings 读取）
- ❌ 绕过 Pydantic Schema 直接返回 ORM 对象
- ❌ SSE 端点使用短轮询代替（必须是 text/event-stream）
- ❌ API 响应格式与 docs/api-spec.md 不一致

## 依赖管理铁律

**可自由引入：**
- fastapi, uvicorn, sqlalchemy, pydantic, pydantic-settings
- psycopg2-binary, aiosqlite
- sse-starlette
- httpx (API 测试用)

**需要确认：**
- 其他 Web 框架 (Flask, Django)
- ORM 替代 (Peewee, Tortoise ORM)

## 测试要求

完成每个路由后必须写测试，放入 `tests/test_backend/`。
至少测试: 所有端点的 200 响应、SSE 推送、错误处理。

```bash
uv run pytest tests/test_backend/ -v
```

## 启动命令

```bash
# 开发模式
uv run uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
