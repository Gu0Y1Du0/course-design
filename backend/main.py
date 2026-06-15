"""main.py — FastAPI 应用入口

组装路由、中间件、生命周期管理。
"""

from contextlib import asynccontextmanager
from datetime import datetime, timezone

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .config import settings
from .database import init_db
from .routers import metrics, realtime, demo


@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用生命周期: 启动时初始化数据库表"""
    await init_db()
    yield


app = FastAPI(
    title="电商用户行为实时分析系统 API",
    description="基于 Flume+Kafka+PyFlink 的电商用户行为实时分析",
    version="1.0.0",
    lifespan=lifespan,
)

# ── CORS 中间件 ──
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── 全局异常处理器 ──


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """统一错误响应格式"""
    return JSONResponse(
        status_code=500,
        content={
            "code": 500,
            "message": "Internal Server Error",
            "detail": str(exc),
        },
    )


# ── 路由注册 ──
app.include_router(metrics.router, prefix="/api/v1")
app.include_router(realtime.router, prefix="/api/v1")
app.include_router(demo.router, prefix="/api/v1")


# ── 健康检查 ──
@app.get("/api/v1/health")
async def health():
    """服务健康检查"""
    return {
        "status": "ok",
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }
